/*
 * Kibbly: autonomous feeder demo for the NUCLEO-F439ZI
 *
 * No button needed: the HC-SR04 sees an animal at the bowl, the STM32 asks the ESP32-CAM
 * (PHOTO,<meal dog>), the AI answers (DOG,<who>,<percent>,<action>) and the motor serves
 * or not. The meals follow the calling order: Biscuit's meal first, then Mochi's.
 * During a meal the dog gets bursts while it stays; another dog is blocked. When every
 * dog has eaten, all dogs are blocked (no seconds) until the blue button starts a new day.
 *
 * A demo program built from the three tested parts (firmware/tests/stepper_drv8825,
 * ultrasonic_hc_sr04, esp32_link). The final feeder program (schedule from the app,
 * scale, sound) can start from it. Message list: firmware/esp32_feeder_link/README.md.
 *
 * Board: NUCLEO-F439ZI. Same project steps as the tests: new STM32CubeIDE project for the
 * board, answer "No" to "Initialize all peripherals with their default Mode?", replace
 * Core/Src/main.c with this file.
 *
 * Wiring (all already used by the tests):
 *   Motor       STEP PE9, DIR PF13, EN PF15 (circuit 1)
 *   Ultrasonic  TRIG PD14, ECHO PD15 through the divider (circuit 3)
 *   Camera      USART6: PC6 TX through 1 kohm to IO14, PC7 RX from IO15 (circuit 5)
 *   Laptop      USART3: PD8 TX, PD9 RX, the ST-LINK virtual COM port, 115200 baud
 *   Button      B1 blue (PC13): new day, every dog may eat again
 * LEDs: LD1 green while the motor turns, LD2 blue blinks while the feeder watches,
 *       LD3 red for a block or when the camera does not answer.
 */
#include "main.h"
#include <string.h>

/* Meals: the owner's calling order, one meal each */
static const char *const MEAL_ORDER[] = {"biscuit", "mochi"};
#define MEAL_COUNT (sizeof(MEAL_ORDER) / sizeof(MEAL_ORDER[0]))
#define MEAL_GRAMS 60U          /* per meal: 3 bursts, short enough to show live */
#define BURST_STEPS 3200U       /* one auger turn, about 20 g */
#define BURST_GRAMS 20U
#define UNKNOWN_STEPS 800U      /* a quarter turn, about 5 g, once per meal */

/* Presence at the bowl */
#define PRESENT_MM 250U         /* closer than 25 cm: an animal at the bowl (tune with the sensor test) */
#define CLEAR_MM 300U           /* farther than 30 cm: the bowl is clear again */
#define PRESENT_HOLD_MS 300U    /* must stay that close for 0.3 s, so a hand passing by does not count */
#define CLEAR_HOLD_MS 1500U
#define CLEAR_WAIT_MAX_MS 8000U /* after a block, check again after 8 s if the animal is still there */

/* Timing */
#define RECHECK_MS 1000U        /* between two bursts: check the dog is still the right one */
#define NOTHING_PAUSE_MS 2000U
#define ERROR_PAUSE_MS 5000U
#define WAIT_TRIES 3
#define ANSWER_WAIT_MS 12000U   /* the camera answers in about 1 s, at most 11 s */
#define SONAR_PERIOD_MS 70U     /* at least 60 ms between measurements so old echoes die out */
#define HALF_PERIOD_US 625U     /* 800 steps per second: one turn in 4 s */
#define POSITION_EVERY 40U      /* P,<steps> every 40 steps, about every 50 ms, for the 3D page */
#define LINE_MAX 96U

static void SystemClock_Config(void);
static void gpio_init(void);
static void uarts_init(void);
static void put(USART_TypeDef *uart, const char *text);
static void print_number(uint32_t value);
static int read_line(USART_TypeDef *uart, char *line, uint32_t *length);
static uint32_t distance_mm(void);
static int still_present(void);
static void wait_until_clear(void);
static int ask_camera(const char *meal_dog, char *answer);
static const char *action_of(const char *dog_line);
static void visit(void);
static void dispense(uint32_t steps, const char *why);
static void meal_done(void);
static void new_day(void);
static void print_meal(void);
static int link_check(void);
static void delay_us(uint32_t us);
static uint32_t micros(void);
static void led(uint16_t pin, int on);

static uint32_t meal_index;      /* which dog's meal is running; MEAL_COUNT means all fed */
static uint32_t served_grams;    /* in the running meal */
static int unknown_given;        /* the small portion for an unknown dog, once per meal */
static uint32_t motor_position;  /* steps since power on, for the 3D page */
static uint32_t last_sonar_ms;
static char camera_line[LINE_MAX];
static uint32_t camera_length;

int main(void)
{
  HAL_Init();
  SystemClock_Config();
  gpio_init();
  uarts_init();

  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
  DWT->CYCCNT = 0;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

  put(USART3, "\r\nKibbly feeder demo: ultrasonic, camera, AI, motor. No button needed.\r\n");
  put(USART3, "MODE,1\r\n");
  HAL_Delay(1500);
  if (!link_check())
  {
    put(USART3, "INFO,camera not answering yet: the feeder keeps trying at every visit\r\n");
  }
  new_day();

  uint32_t near_since = 0, last_report = 0, last_blink = 0;
  while (1)
  {
    if (HAL_GPIO_ReadPin(GPIOC, GPIO_PIN_13) == GPIO_PIN_SET)
    {
      new_day();
      HAL_Delay(1000);
    }

    uint32_t mm = distance_mm();
    uint32_t now = HAL_GetTick();
    if (now - last_report >= 500U)
    {
      last_report = now;
      put(USART3, "D,");
      if (mm)
      {
        print_number(mm);
      }
      else
      {
        put(USART3, "-1");
      }
      put(USART3, "\r\n");
    }
    if (now - last_blink >= 500U)
    {
      last_blink = now;
      HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_7);
    }

    if (mm && mm < PRESENT_MM)
    {
      if (!near_since)
      {
        near_since = now ? now : 1U;
      }
      if (now - near_since >= PRESENT_HOLD_MS)
      {
        led(GPIO_PIN_7, 0);
        visit();
        near_since = 0;
      }
    }
    else
    {
      near_since = 0;
    }
  }
}

/* One animal at the bowl, from the first photo until it leaves or its meal is done. */
static void visit(void)
{
  char answer[LINE_MAX];
  int tries = 0;

  put(USART3, "PRESENT\r\n");
  while (1)
  {
    const char *meal_dog = (meal_index < MEAL_COUNT) ? MEAL_ORDER[meal_index] : NULL;
    const char *action = ask_camera(meal_dog, answer) ? action_of(answer) : "error";

    if (strcmp(action, "serve") == 0 && meal_dog)
    {
      led(GPIO_PIN_14, 0);
      dispense(BURST_STEPS, "serve");
      served_grams += BURST_GRAMS;
      put(USART3, "INFO,");
      put(USART3, meal_dog);
      put(USART3, " has ");
      print_number(served_grams);
      put(USART3, " g of ");
      print_number(MEAL_GRAMS);
      put(USART3, " g\r\n");
      if (served_grams >= MEAL_GRAMS)
      {
        meal_done();
        wait_until_clear();
        return;
      }
      HAL_Delay(RECHECK_MS);
      if (!still_present())
      {
        put(USART3, "INFO,the dog left: its meal goes on at the next visit\r\n");
        return;
      }
      tries = 0;
      continue;  /* check again: still the same dog? */
    }
    if (strcmp(action, "unknown_portion") == 0)
    {
      if (!unknown_given)
      {
        dispense(UNKNOWN_STEPS, "unknown dog small portion");
        unknown_given = 1;
      }
      else
      {
        put(USART3, "NOFEED,unknown dog already had its portion\r\n");
      }
      wait_until_clear();
      return;
    }
    if (strcmp(action, "block") == 0 || strcmp(action, "serve") == 0)
    {
      put(USART3, meal_dog ? "NOFEED,block: not this meal's dog\r\n" : "NOFEED,block: every dog has eaten\r\n");
      led(GPIO_PIN_14, 1);
      wait_until_clear();
      led(GPIO_PIN_14, 0);
      return;
    }
    if (strcmp(action, "wait") == 0 && ++tries < WAIT_TRIES)
    {
      put(USART3, "INFO,unsure between two dogs, looking again\r\n");
      HAL_Delay(2000);
      continue;
    }
    if (strcmp(action, "nothing") == 0 || strcmp(action, "wait") == 0)
    {
      put(USART3, "NOFEED,");
      put(USART3, action);
      put(USART3, "\r\n");
      HAL_Delay(NOTHING_PAUSE_MS);
      return;
    }
    /* error: camera or AI server not answering. No food without recognition in this demo. */
    put(USART3, "NOFEED,error: check the camera power and that the AI server runs on the laptop\r\n");
    for (int i = 0; i < 10; i++)
    {
      HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_14);
      HAL_Delay(ERROR_PAUSE_MS / 10U);
    }
    led(GPIO_PIN_14, 0);
    return;
  }
}

/* Sends PHOTO and waits for the DOG line. Returns 1 with the line in answer, 0 on time out. */
static int ask_camera(const char *meal_dog, char *answer)
{
  while (read_line(USART6, camera_line, &camera_length))
  {
  }  /* drop anything old */

  put(USART3, "PHOTO\r\n");
  put(USART3, "stm> PHOTO");
  put(USART6, "PHOTO");
  if (meal_dog)
  {
    put(USART3, ",");
    put(USART3, meal_dog);
    put(USART6, ",");
    put(USART6, meal_dog);
  }
  put(USART3, "\r\n");
  put(USART6, "\n");

  uint32_t start = HAL_GetTick();
  while (HAL_GetTick() - start < ANSWER_WAIT_MS)
  {
    if (read_line(USART6, camera_line, &camera_length))
    {
      put(USART3, "cam> ");
      put(USART3, camera_line);
      put(USART3, "\r\n");
      if (strncmp(camera_line, "DOG,", 4) == 0)
      {
        strcpy(answer, camera_line);
        put(USART6, "OK\n");
        put(USART3, "AI,");
        put(USART3, answer + 4);
        put(USART3, "\r\n");
        return 1;
      }
    }
  }
  put(USART3, "INFO,no answer from the camera\r\n");
  return 0;
}

/* DOG,<who>,<percent>,<action>: the action is after the third comma */
static const char *action_of(const char *dog_line)
{
  const char *p = dog_line;
  for (int commas = 0; commas < 3; commas++)
  {
    p = strchr(p, ',');
    if (!p)
    {
      return "error";
    }
    p++;
  }
  return p;
}

static void dispense(uint32_t steps, const char *why)
{
  put(USART3, "FEED,1,");
  put(USART3, why);
  put(USART3, "\r\n");
  led(GPIO_PIN_0, 1);
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_RESET);  /* EN low: motor on */
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_13, GPIO_PIN_SET);    /* DIR: toward the outlet */
  delay_us(5);
  for (uint32_t i = 0; i < steps; i++)
  {
    HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_SET);
    delay_us(HALF_PERIOD_US);
    HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_RESET);
    delay_us(HALF_PERIOD_US);
    motor_position++;
    if (motor_position % POSITION_EVERY == 0U)
    {
      put(USART3, "P,");
      print_number(motor_position);
      put(USART3, "\r\n");
    }
  }
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_SET);    /* motor off: free and cool */
  led(GPIO_PIN_0, 0);
  put(USART3, "STOP,");
  print_number(motor_position);
  put(USART3, "\r\n");
}

static void meal_done(void)
{
  put(USART3, "INFO,meal of ");
  put(USART3, MEAL_ORDER[meal_index]);
  put(USART3, " done\r\n");
  meal_index++;
  served_grams = 0;
  unknown_given = 0;
  print_meal();
}

static void new_day(void)
{
  meal_index = 0;
  served_grams = 0;
  unknown_given = 0;
  put(USART3, "INFO,new day: meals in the order");
  for (uint32_t i = 0; i < MEAL_COUNT; i++)
  {
    put(USART3, " ");
    put(USART3, MEAL_ORDER[i]);
  }
  put(USART3, ", ");
  print_number(MEAL_GRAMS);
  put(USART3, " g each\r\n");
  print_meal();
}

static void print_meal(void)
{
  if (meal_index < MEAL_COUNT)
  {
    put(USART3, "INFO,now serving the meal of ");
    put(USART3, MEAL_ORDER[meal_index]);
    put(USART3, "\r\n");
  }
  else
  {
    put(USART3, "INFO,every dog has eaten: no seconds until the blue button starts a new day\r\n");
  }
}

/* PING the camera for up to 25 s: it answers only after joining WiFi */
static int link_check(void)
{
  put(USART3, "Checking the camera link (PING)...\r\n");
  for (int tries = 0; tries < 12; tries++)
  {
    put(USART6, "PING\n");
    uint32_t start = HAL_GetTick();
    while (HAL_GetTick() - start < 2000U)
    {
      if (read_line(USART6, camera_line, &camera_length) && strncmp(camera_line, "OK", 2) == 0)
      {
        put(USART3, "INFO,camera link OK\r\n");
        return 1;
      }
    }
    HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_14);
  }
  led(GPIO_PIN_14, 0);
  return 0;
}

/* Waits until the bowl is clear for CLEAR_HOLD_MS, or CLEAR_WAIT_MAX_MS at most */
static void wait_until_clear(void)
{
  uint32_t start = HAL_GetTick(), clear_since = 0;
  while (HAL_GetTick() - start < CLEAR_WAIT_MAX_MS)
  {
    uint32_t mm = distance_mm();
    if (!mm || mm > CLEAR_MM)
    {
      if (!clear_since)
      {
        clear_since = HAL_GetTick();
      }
      if (HAL_GetTick() - clear_since >= CLEAR_HOLD_MS)
      {
        put(USART3, "INFO,bowl clear\r\n");
        return;
      }
    }
    else
    {
      clear_since = 0;
    }
  }
}

static int still_present(void)
{
  for (int i = 0; i < 3; i++)
  {
    uint32_t mm = distance_mm();
    if (mm && mm < CLEAR_MM)
    {
      return 1;
    }
  }
  return 0;
}

/* One HC-SR04 measurement in mm; 0 when there is no echo or nothing in range */
static uint32_t distance_mm(void)
{
  while (HAL_GetTick() - last_sonar_ms < SONAR_PERIOD_MS)
  {
  }
  last_sonar_ms = HAL_GetTick();

  if (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_SET)
  {
    return 0;  /* echo stuck high */
  }
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET);
  delay_us(10);
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);

  uint32_t t = micros();
  while (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_RESET)
  {
    if (micros() - t > 30000U)
    {
      return 0;  /* no echo */
    }
  }
  t = micros();
  while (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_SET)
  {
    if (micros() - t > 40000U)
    {
      return 0;
    }
  }
  uint32_t echo_us = micros() - t;
  return (echo_us > 25000U) ? 0U : (echo_us * 10U) / 58U;
}

/* Collects characters; returns 1 when a full line is ready in line (without \r or \n). */
static int read_line(USART_TypeDef *uart, char *line, uint32_t *length)
{
  while (uart->SR & (USART_SR_RXNE | USART_SR_ORE))
  {
    char c = (char)(uart->DR & 0xFFU);  /* reading SR then DR also clears an overrun */
    if (c == '\r' || c == '\n')
    {
      if (*length > 0U)
      {
        line[*length] = '\0';
        *length = 0U;
        return 1;
      }
    }
    else if (*length < LINE_MAX - 1U)
    {
      line[(*length)++] = c;
    }
  }
  return 0;
}

static void led(uint16_t pin, int on)
{
  HAL_GPIO_WritePin(GPIOB, pin, on ? GPIO_PIN_SET : GPIO_PIN_RESET);
}

static void put(USART_TypeDef *uart, const char *text)
{
  while (*text)
  {
    while (!(uart->SR & USART_SR_TXE))
    {
    }
    uart->DR = (uint8_t)*text++;
  }
}

static void print_number(uint32_t value)
{
  char digits[11];
  int i = 10;
  digits[i] = '\0';
  do
  {
    digits[--i] = (char)('0' + value % 10U);
    value /= 10U;
  } while (value && i > 0);
  put(USART3, &digits[i]);
}

/* Microseconds from the cycle counter; wraps every 268 s at 16 MHz, harmless for short waits */
static uint32_t micros(void)
{
  return DWT->CYCCNT / (SystemCoreClock / 1000000U);
}

static void delay_us(uint32_t us)
{
  uint32_t start = DWT->CYCCNT;
  uint32_t ticks = us * (SystemCoreClock / 1000000U);
  while ((DWT->CYCCNT - start) < ticks)
  {
  }
}

static void gpio_init(void)
{
  GPIO_InitTypeDef g = {0};

  __HAL_RCC_GPIOB_CLK_ENABLE();
  __HAL_RCC_GPIOC_CLK_ENABLE();
  __HAL_RCC_GPIOD_CLK_ENABLE();
  __HAL_RCC_GPIOE_CLK_ENABLE();
  __HAL_RCC_GPIOF_CLK_ENABLE();

  /* levels set before the pins become outputs: motor off, STEP, DIR and TRIG low, LEDs off */
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_SET);
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_13, GPIO_PIN_RESET);
  HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_RESET);
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14, GPIO_PIN_RESET);

  g.Mode = GPIO_MODE_OUTPUT_PP;
  g.Pull = GPIO_NOPULL;
  g.Speed = GPIO_SPEED_FREQ_LOW;
  g.Pin = GPIO_PIN_9;                               /* STEP */
  HAL_GPIO_Init(GPIOE, &g);
  g.Pin = GPIO_PIN_13 | GPIO_PIN_15;                /* DIR, EN */
  HAL_GPIO_Init(GPIOF, &g);
  g.Pin = GPIO_PIN_14;                              /* TRIG */
  HAL_GPIO_Init(GPIOD, &g);
  g.Pin = GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14;    /* LD1 green, LD2 blue, LD3 red */
  HAL_GPIO_Init(GPIOB, &g);

  g.Mode = GPIO_MODE_INPUT;
  g.Pin = GPIO_PIN_15;                              /* ECHO: the 2 kohm of the divider holds it low */
  HAL_GPIO_Init(GPIOD, &g);
  g.Pin = GPIO_PIN_13;                              /* B1 blue button: high when pressed */
  HAL_GPIO_Init(GPIOC, &g);

  g.Mode = GPIO_MODE_AF_PP;
  g.Pull = GPIO_PULLUP;
  g.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
  g.Alternate = GPIO_AF7_USART3;                    /* PD8 TX, PD9 RX: ST-LINK virtual COM port */
  g.Pin = GPIO_PIN_8 | GPIO_PIN_9;
  HAL_GPIO_Init(GPIOD, &g);
  g.Alternate = GPIO_AF8_USART6;                    /* PC6 TX, PC7 RX: the ESP32-CAM */
  g.Pin = GPIO_PIN_6 | GPIO_PIN_7;
  HAL_GPIO_Init(GPIOC, &g);
}

/* Both at 115200 baud, 8 bits, no parity, 1 stop bit. APB1 and APB2 run at 16 MHz here. */
static void uarts_init(void)
{
  __HAL_RCC_USART3_CLK_ENABLE();
  __HAL_RCC_USART6_CLK_ENABLE();
  USART3->BRR = (SystemCoreClock + 57600U) / 115200U;
  USART3->CR1 = USART_CR1_TE | USART_CR1_RE | USART_CR1_UE;
  USART6->BRR = (SystemCoreClock + 57600U) / 115200U;
  USART6->CR1 = USART_CR1_TE | USART_CR1_RE | USART_CR1_UE;
}

/* 16 MHz from the internal HSI oscillator, as in the tests */
static void SystemClock_Config(void)
{
  RCC_OscInitTypeDef osc = {0};
  RCC_ClkInitTypeDef clk = {0};

  osc.OscillatorType = RCC_OSCILLATORTYPE_HSI;
  osc.HSIState = RCC_HSI_ON;
  osc.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;
  osc.PLL.PLLState = RCC_PLL_NONE;
  if (HAL_RCC_OscConfig(&osc) != HAL_OK)
  {
    Error_Handler();
  }

  clk.ClockType = RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_SYSCLK | RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2;
  clk.SYSCLKSource = RCC_SYSCLKSOURCE_HSI;
  clk.AHBCLKDivider = RCC_SYSCLK_DIV1;
  clk.APB1CLKDivider = RCC_HCLK_DIV1;
  clk.APB2CLKDivider = RCC_HCLK_DIV1;
  if (HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_0) != HAL_OK)
  {
    Error_Handler();
  }
}

void Error_Handler(void)
{
  __disable_irq();
  while (1)
  {
  }
}
