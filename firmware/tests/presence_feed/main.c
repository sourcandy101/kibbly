/*
 * Kibbly: presence feeding demo (circuit 1 motor and circuit 3 ultrasonic sensor together)
 *
 * Board: NUCLEO-F439ZI. Same project steps as firmware/tests/stepper_drv8825:
 * new STM32CubeIDE project for the board, answer "No" to "Initialize all
 * peripherals with their default Mode?", replace Core/Src/main.c with this file.
 *
 * Wiring (hardware/04_wiring_list.md, sections 6B and 8):
 *   STEP  PE9  (D6)   carrier S        TRIG  PD14 (D10)  sensor Trig
 *   DIR   PF13 (D7)   carrier D        ECHO  PD15 (D9)   sensor Echo through the divider
 *   EN    PF15 (D2)   carrier E, low = motor on
 *
 * What it does:
 *   1. Measures the distance ten times a second.
 *   2. Something closer than PRESENCE_CM for TRIGGER_READINGS readings in a row: the motor
 *      turns OPEN_STEPS forward (open), holds for OPEN_HOLD_MS, turns back (close), then
 *      switches off so it stays cool.
 *   3. It opens again only after the sensor has read clear for CLEAR_READINGS readings in a
 *      row, so an animal standing at the bowl does not make it open again and again.
 *
 * Messages on the ST-LINK virtual COM port, 115200 baud.
 * LEDs: LD1 green = something closer than PRESENCE_CM, LD2 blue = motor on,
 *       LD3 red = the sensor gives no answer (check its wiring).
 */
#include "main.h"

/* Settings to adjust */
#define OPEN_STEPS 800U        /* how far it turns to open: 3200 is one full turn, 800 a quarter turn (90 degrees) */
#define OPEN_FORWARD 1         /* 1 or 0: swap if it opens the wrong way */
#define OPEN_HOLD_MS 1000U     /* how long it stays open */
#define PRESENCE_CM 40U        /* closer than this counts as an animal */
#define TRIGGER_READINGS 3U    /* readings in a row needed to open (0.3 s): one stray reading cannot open it */
#define CLEAR_READINGS 5U      /* clear readings in a row needed before it can open again (0.5 s) */

/* Fixed by the hardware */
#define HALF_PERIOD_US 625U    /* 800 steps per second: a quarter turn in 1 s, as in the stepper test */
#define WAIT_RISE_US 30000U
#define WAIT_FALL_US 40000U
#define PERIOD_MS 100U

enum { SONAR_OK = 0, SONAR_NO_ECHO = 1, SONAR_ECHO_STUCK_HIGH = 2, SONAR_OUT_OF_RANGE = 3 };

/* Last state, also readable through the debugger */
volatile struct
{
  uint32_t readings;
  uint32_t status;
  uint32_t distance_mm;
  uint32_t feeds;
} feeder;

static void SystemClock_Config(void);
static void gpio_init(void);
static void uart_init(void);
static void uart_print(const char *text);
static void uart_print_number(uint32_t value);
static void print_distance(uint32_t distance_mm);
static uint32_t micros_since(uint32_t start_cycles);
static void delay_us(uint32_t us);
static uint32_t measure(uint32_t *echo_us);
static void motor_enable(int on);
static void motor_steps(uint32_t steps, int forward);
static void feed_once(uint32_t distance_mm);

int main(void)
{
  uint32_t near_count = 0;
  uint32_t clear_count = CLEAR_READINGS;   /* ready at start */
  int armed = 1;
  uint32_t last_status = 0xFFFFFFFFU;

  HAL_Init();
  SystemClock_Config();
  gpio_init();
  uart_init();

  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
  DWT->CYCCNT = 0;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

  uart_print("\r\nKibbly presence feeding demo. Ready: waiting for an animal closer than ");
  uart_print_number(PRESENCE_CM);
  uart_print(" cm\r\n");

  while (1)
  {
    uint32_t started = HAL_GetTick();
    uint32_t echo_us = 0;
    uint32_t status = measure(&echo_us);
    uint32_t distance_mm = (status == SONAR_OK) ? (echo_us * 10U) / 58U : 0U;
    int near = (status == SONAR_OK) && (distance_mm < PRESENCE_CM * 10U);
    int clear = (status == SONAR_OUT_OF_RANGE) || ((status == SONAR_OK) && !near);

    feeder.readings++;
    feeder.status = status;
    feeder.distance_mm = distance_mm;

    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0, near ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, (status == SONAR_NO_ECHO || status == SONAR_ECHO_STUCK_HIGH) ? GPIO_PIN_SET : GPIO_PIN_RESET);

    /* Report a sensor fault once when it starts and once when it ends, not ten times a second */
    if ((status == SONAR_NO_ECHO || status == SONAR_ECHO_STUCK_HIGH) && status != last_status)
    {
      uart_print(status == SONAR_NO_ECHO ? "Sensor: no echo, check its wiring\r\n" : "Sensor: echo stays high, check the divider\r\n");
    }
    else if ((last_status == SONAR_NO_ECHO || last_status == SONAR_ECHO_STUCK_HIGH) && status != last_status)
    {
      uart_print("Sensor answering again\r\n");
    }
    last_status = status;

    near_count = near ? near_count + 1U : 0U;
    clear_count = clear ? clear_count + 1U : 0U;

    if (!armed && clear_count >= CLEAR_READINGS)
    {
      armed = 1;
      uart_print("Clear: ready for the next animal\r\n");
    }

    if (armed && near_count >= TRIGGER_READINGS)
    {
      feed_once(distance_mm);
      armed = 0;
      near_count = 0;
      clear_count = 0;
      uart_print("Waiting for the animal to move away\r\n");
    }

    while ((HAL_GetTick() - started) < PERIOD_MS)
    {
    }
  }
}

/* Open, hold, close, then motor off */
static void feed_once(uint32_t distance_mm)
{
  feeder.feeds++;
  uart_print("Animal at ");
  print_distance(distance_mm);
  uart_print(" cm: opening (feed ");
  uart_print_number(feeder.feeds);
  uart_print(")\r\n");

  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_7, GPIO_PIN_SET);   /* LD2 on: motor on */
  motor_enable(1);
  HAL_Delay(5);                                          /* driver wakes up before the first step */
  motor_steps(OPEN_STEPS, OPEN_FORWARD);

  uart_print("Open: holding ");
  uart_print_number(OPEN_HOLD_MS / 1000U);
  uart_print(" s\r\n");
  HAL_Delay(OPEN_HOLD_MS);                               /* motor stays on, so it holds the open position */

  uart_print("Closing\r\n");
  motor_steps(OPEN_STEPS, !OPEN_FORWARD);
  HAL_Delay(100);                                        /* let it settle before releasing */
  motor_enable(0);
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_7, GPIO_PIN_RESET);
  uart_print("Closed, motor off\r\n");
}

/* EN is active low: 0 V turns the motor on */
static void motor_enable(int on)
{
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, on ? GPIO_PIN_RESET : GPIO_PIN_SET);
}

static void motor_steps(uint32_t steps, int forward)
{
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_13, forward ? GPIO_PIN_SET : GPIO_PIN_RESET);
  delay_us(5);  /* let DIR settle before the first step */
  for (uint32_t i = 0; i < steps; i++)
  {
    HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_SET);
    delay_us(HALF_PERIOD_US);
    HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_RESET);
    delay_us(HALF_PERIOD_US);
  }
}

/* One measurement. Returns a SONAR_ status and the echo pulse length in microseconds. */
static uint32_t measure(uint32_t *echo_us)
{
  uint32_t t;

  if (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_SET)
  {
    return SONAR_ECHO_STUCK_HIGH;
  }

  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET);
  delay_us(10);
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);

  t = DWT->CYCCNT;
  while (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_RESET)
  {
    if (micros_since(t) > WAIT_RISE_US)
    {
      return SONAR_NO_ECHO;
    }
  }

  t = DWT->CYCCNT;
  while (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_SET)
  {
    if (micros_since(t) > WAIT_FALL_US)
    {
      return SONAR_ECHO_STUCK_HIGH;
    }
  }
  *echo_us = micros_since(t);

  return (*echo_us > 25000U) ? SONAR_OUT_OF_RANGE : SONAR_OK;
}

/* Microseconds since a cycle counter value. The subtraction is done on raw cycles,
   so it stays right when the counter wraps (every 268 s at 16 MHz). */
static uint32_t micros_since(uint32_t start_cycles)
{
  return (DWT->CYCCNT - start_cycles) / (SystemCoreClock / 1000000U);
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
  g.Pin = GPIO_PIN_9;                                 /* STEP */
  HAL_GPIO_Init(GPIOE, &g);
  g.Pin = GPIO_PIN_13 | GPIO_PIN_15;                  /* DIR, EN */
  HAL_GPIO_Init(GPIOF, &g);
  g.Pin = GPIO_PIN_14;                                /* TRIG */
  HAL_GPIO_Init(GPIOD, &g);
  g.Pin = GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14;      /* LD1, LD2, LD3 */
  HAL_GPIO_Init(GPIOB, &g);

  g.Mode = GPIO_MODE_INPUT;                           /* ECHO: the 2 kohm holds it low */
  g.Pin = GPIO_PIN_15;
  HAL_GPIO_Init(GPIOD, &g);

  g.Mode = GPIO_MODE_AF_PP;                           /* PD8: USART3 TX to the ST-LINK */
  g.Pull = GPIO_PULLUP;
  g.Speed = GPIO_SPEED_FREQ_VERY_HIGH;
  g.Alternate = GPIO_AF7_USART3;
  g.Pin = GPIO_PIN_8;
  HAL_GPIO_Init(GPIOD, &g);
}

/* USART3 is wired to the ST-LINK virtual COM port on the NUCLEO-144 boards */
static void uart_init(void)
{
  __HAL_RCC_USART3_CLK_ENABLE();
  USART3->BRR = (SystemCoreClock + 57600U) / 115200U;
  USART3->CR1 = USART_CR1_TE | USART_CR1_UE;
}

static void uart_print(const char *text)
{
  while (*text)
  {
    while (!(USART3->SR & USART_SR_TXE))
    {
    }
    USART3->DR = (uint8_t)*text++;
  }
}

static void uart_print_number(uint32_t value)
{
  char digits[11];
  int i = 10;
  digits[i] = '\0';
  do
  {
    digits[--i] = (char)('0' + value % 10U);
    value /= 10U;
  } while (value && i > 0);
  uart_print(&digits[i]);
}

static void print_distance(uint32_t distance_mm)
{
  uart_print_number(distance_mm / 10U);
  uart_print(".");
  uart_print_number(distance_mm % 10U);
}

/* 16 MHz from the internal HSI oscillator, as in the component tests */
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
