/*
 * Kibbly: ESP32-CAM link test for circuit 5, with the motor of circuit 1
 *
 * Board: NUCLEO-F439ZI. Same project steps as firmware/tests/stepper_drv8825:
 * new STM32CubeIDE project for the board, answer "No" to "Initialize all
 * peripherals with their default Mode?", replace Core/Src/main.c with this file.
 *
 * Wiring:
 *   USART6 TX  PC6 (D16, CN7 pin 1)   through 1 kohm to ESP32-CAM IO14 (circuit 5)
 *   USART6 RX  PC7 (D21, CN7 pin 11)  from ESP32-CAM IO15
 *   USART3     PD8 TX, PD9 RX         the ST-LINK virtual COM port (the Nucleo USB cable), 115200 baud
 *   Motor      STEP PE9, DIR PF13, EN PF15 (circuit 1, as in the stepper test)
 *   Button     B1, the blue USER button (PC13)
 * The camera must run firmware/esp32_feeder_link.
 *
 * What it does:
 *   1. At start: sends PING to the camera. Answer OK: LD1 (green) blinks 3 times, "link OK".
 *      No answer: LD3 (red) stays on, "no answer from the camera" with what to check.
 *   2. Blue button: sends PHOTO,biscuit (Biscuit's meal).
 *   3. Any line typed in a serial monitor on the laptop goes to the camera, for example
 *      PHOTO,mochi or STATUS. Every line from the camera is shown with "cam>" in front.
 *   4. On the camera answer DOG,<who>,<percent>,<action>:
 *        serve            LD1 on, the motor turns one turn (about 20 g), LD1 off
 *        unknown_portion  the motor turns a quarter turn (a small portion)
 *        block            LD3 (red) on for 2 s, no food
 *        anything else    LD2 (blue) on for 1 s, no food
 *      It also prints AI,... and P,<steps> lines, so hardware/live_demo (the 3D dispenser)
 *      follows the real motor.
 */
#include "main.h"
#include <string.h>

#define MEAL_DOG "biscuit"     /* the dog whose meal the blue button checks */
#define STEPS_PER_TURN 3200U   /* 200 full steps times 16 microsteps */
#define HALF_PERIOD_US 625U    /* 800 steps per second: one turn in 4 s */
#define POSITION_EVERY 40U     /* print P,<steps> every 40 steps, about every 50 ms */
#define ANSWER_WAIT_MS 12000U  /* the camera answers in about 1 s, at most 11 s */
#define LINE_MAX 96U

static void SystemClock_Config(void);
static void gpio_init(void);
static void uarts_init(void);
static void put(USART_TypeDef *uart, const char *text);
static void print_number(uint32_t value);
static int read_line(USART_TypeDef *uart, char *line, uint32_t *length);
static void send_to_camera(const char *line);
static void handle_camera_line(const char *line);
static int wait_for_camera(const char *expected, uint32_t wait_ms);
static void delay_us(uint32_t us);
static void motor_turn(uint32_t steps);
static void led(uint16_t pin, int on);

static uint32_t motor_position;  /* steps since power on, for the 3D page */
static char laptop_line[LINE_MAX], camera_line[LINE_MAX];
static uint32_t laptop_length, camera_length;

int main(void)
{
  HAL_Init();
  SystemClock_Config();
  gpio_init();
  uarts_init();

  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
  DWT->CYCCNT = 0;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

  put(USART3, "\r\nKibbly ESP32-CAM link test: PC6 to IO14, IO15 to PC7, 115200 baud\r\n");
  HAL_Delay(1500);  /* the camera may be starting at the same time */

  /* The camera answers only after joining WiFi (up to 20 s after power on): ask again for 25 s */
  put(USART3, "Checking the link (PING)...\r\n");
  int answered = 0;
  for (int tries = 0; tries < 12 && !answered; tries++)
  {
    send_to_camera("PING");
    answered = wait_for_camera("OK", 2000);
    HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_7);  /* LD2 blinks while waiting */
  }
  led(GPIO_PIN_7, 0);
  if (answered)
  {
    put(USART3, "INFO,link OK. Press the blue button for PHOTO," MEAL_DOG ", or type a line for the camera.\r\n");
    for (int i = 0; i < 6; i++)
    {
      HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_0);
      HAL_Delay(200);
    }
  }
  else
  {
    led(GPIO_PIN_14, 1);
    put(USART3, "INFO,no answer from the camera. Check: PC6 to resistor to IO14, IO15 to PC7, GND shared, "
                "camera on 5V (not 3V3), microSD slot empty, camera runs esp32_feeder_link.\r\n");
  }

  uint32_t last_press = 0;
  while (1)
  {
    if (read_line(USART3, laptop_line, &laptop_length))
    {
      send_to_camera(laptop_line);
    }
    if (read_line(USART6, camera_line, &camera_length))
    {
      handle_camera_line(camera_line);
    }
    if (HAL_GPIO_ReadPin(GPIOC, GPIO_PIN_13) == GPIO_PIN_SET && HAL_GetTick() - last_press > 1000U)
    {
      last_press = HAL_GetTick();
      put(USART3, "PRESENT\r\n");  /* the button stands in for the ultrasonic sensor */
      send_to_camera("PHOTO," MEAL_DOG);
    }
  }
}

static void send_to_camera(const char *line)
{
  put(USART3, "stm> ");
  put(USART3, line);
  put(USART3, "\r\n");
  if (strncmp(line, "PHOTO", 5) == 0)
  {
    put(USART3, "PHOTO\r\n");
  }
  put(USART6, line);
  put(USART6, "\n");
}

static void handle_camera_line(const char *line)
{
  put(USART3, "cam> ");
  put(USART3, line);
  put(USART3, "\r\n");
  if (strncmp(line, "DOG,", 4) != 0)
  {
    return;
  }

  /* DOG,<who>,<percent>,<action>: the action is after the third comma */
  const char *action = line;
  for (int commas = 0; commas < 3 && action; commas++)
  {
    action = strchr(action, ',');
    if (action)
    {
      action++;
    }
  }
  put(USART6, "OK\n");
  put(USART3, "AI,");
  put(USART3, line + 4);
  put(USART3, "\r\n");
  if (!action)
  {
    return;
  }

  if (strcmp(action, "serve") == 0)
  {
    put(USART3, "FEED,1,serve\r\n");
    led(GPIO_PIN_0, 1);
    motor_turn(STEPS_PER_TURN);
    led(GPIO_PIN_0, 0);
  }
  else if (strcmp(action, "unknown_portion") == 0)
  {
    put(USART3, "FEED,1,unknown dog small portion\r\n");
    led(GPIO_PIN_0, 1);
    motor_turn(STEPS_PER_TURN / 4U);
    led(GPIO_PIN_0, 0);
  }
  else if (strcmp(action, "block") == 0)
  {
    put(USART3, "NOFEED,block\r\n");
    led(GPIO_PIN_14, 1);
    HAL_Delay(2000);
    led(GPIO_PIN_14, 0);
  }
  else
  {
    put(USART3, "NOFEED,");
    put(USART3, action);
    put(USART3, "\r\n");
    led(GPIO_PIN_7, 1);
    HAL_Delay(1000);
    led(GPIO_PIN_7, 0);
  }
}

/* Waits for a line from the camera that starts with expected; other lines are shown. */
static int wait_for_camera(const char *expected, uint32_t wait_ms)
{
  uint32_t start = HAL_GetTick();
  while (HAL_GetTick() - start < wait_ms)
  {
    if (read_line(USART6, camera_line, &camera_length))
    {
      put(USART3, "cam> ");
      put(USART3, camera_line);
      put(USART3, "\r\n");
      if (strncmp(camera_line, expected, strlen(expected)) == 0)
      {
        return 1;
      }
    }
  }
  return 0;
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

static void motor_turn(uint32_t steps)
{
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_RESET);  /* EN low: motor on */
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_13, GPIO_PIN_SET);    /* DIR: forward, toward the outlet */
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
  put(USART3, "STOP,");
  print_number(motor_position);
  put(USART3, "\r\n");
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

  /* levels set before the pins become outputs: motor off, STEP and DIR low, LEDs off */
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_SET);
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_13, GPIO_PIN_RESET);
  HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_RESET);
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14, GPIO_PIN_RESET);

  g.Mode = GPIO_MODE_OUTPUT_PP;
  g.Pull = GPIO_NOPULL;
  g.Speed = GPIO_SPEED_FREQ_LOW;
  g.Pin = GPIO_PIN_9;                               /* STEP */
  HAL_GPIO_Init(GPIOE, &g);
  g.Pin = GPIO_PIN_13 | GPIO_PIN_15;                /* DIR, EN */
  HAL_GPIO_Init(GPIOF, &g);
  g.Pin = GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14;    /* LD1 green, LD2 blue, LD3 red */
  HAL_GPIO_Init(GPIOB, &g);

  g.Mode = GPIO_MODE_INPUT;                         /* B1 blue button: high when pressed */
  g.Pull = GPIO_NOPULL;
  g.Pin = GPIO_PIN_13;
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

/* 16 MHz from the internal HSI oscillator, as in the stepper test */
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
