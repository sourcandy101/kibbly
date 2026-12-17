/*
 * Kibbly: fill by weight. The motor turns until the scale reads 300 g, then stops. (NOT TESTED on the board yet)
 *
 * Board: NUCLEO-F439ZI. Wiring as in the tests:
 *   Motor   STEP PE9 (D6), DIR PF13 (D7), EN PF15 (D2, low = on)      circuit 1
 *   HX711   DAT PF14 (D4), CLK PE13 (D3)                              load cell
 *   Button  B1 blue (PC13): start a fill
 *
 * What it does:
 *   1. At start: takes the zero (the bowl may already be on the scale: it is counted as zero).
 *   2. Prints the weight about 10 times per second ("weight 123.4 g").
 *   3. Blue button: new zero, then the motor turns forward until the scale reads TARGET_GRAMS
 *      on 2 readings in a row, then stops, waits 2 s and prints the final weight.
 *   Safety: the motor stops after MAX_FILL_MS (hopper empty or jammed) or if the HX711 stops answering.
 * LEDs: LD1 green while the motor turns, LD3 red for a fault.
 */
#include "main.h"

#define TARGET_GRAMS 300
#define COUNTS_PER_GRAM 368     /* measured 17 Dec 2026: 280 g gave 103 150 counts */
#define TARE_READINGS 10U
#define READY_TIMEOUT_MS 500U
#define MAX_FILL_MS 60000U      /* stop after 60 s of turning whatever the weight */
#define HALF_PERIOD_US 625U     /* 800 steps per second: one turn in 4 s, as in the motor test */

static void SystemClock_Config(void);
static void gpio_init(void);
static void uart_init(void);
static void uart_print(const char *text);
static void uart_print_number(uint32_t value);
static void uart_print_signed(int32_t value);
static void delay_us(uint32_t us);
static int hx711_read(int32_t *value);

static int32_t zero;

static void print_grams(const char *label, int32_t change)
{
  int32_t tenths = (int32_t)(((int64_t)change * 10) / COUNTS_PER_GRAM);
  int32_t whole = tenths / 10;
  int32_t part = tenths % 10;
  uart_print(label);
  if (tenths < 0)
  {
    uart_print("-");
    whole = -whole;
    part = -part;
  }
  uart_print_number((uint32_t)whole);
  uart_print(".");
  uart_print_number((uint32_t)part);
  uart_print(" g\r\n");
}

/* Average of n readings; returns 0 if the HX711 does not answer */
static int read_average(uint32_t n, int32_t *out)
{
  int64_t sum = 0;
  int32_t value;
  for (uint32_t i = 0; i < n; i++)
  {
    if (!hx711_read(&value))
    {
      return 0;
    }
    sum += value;
  }
  *out = (int32_t)(sum / (int64_t)n);
  return 1;
}

static void take_zero(void)
{
  while (!read_average(TARE_READINGS, &zero))
  {
    uart_print("HX711 not answering: check VCC (3.3 V), GND, DAT on D4 and CLK on D3\r\n");
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_SET);
  }
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_RESET);
  uart_print("Zero taken\r\n");
}

static void one_step(void)
{
  HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_SET);
  delay_us(HALF_PERIOD_US);
  HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_RESET);
  delay_us(HALF_PERIOD_US);
}

static void fill(void)
{
  int32_t value;
  uint32_t steps = 0, above = 0, last_reading = HAL_GetTick();
  uint32_t started = HAL_GetTick();
  const char *why = "target reached";

  uart_print("FILL: new zero, keep the bowl still\r\n");
  take_zero();
  uart_print("FILL: motor on until ");
  uart_print_number(TARGET_GRAMS);
  uart_print(" g\r\n");

  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_13, GPIO_PIN_SET);    /* DIR forward, toward the outlet */
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_RESET);  /* EN low: motor on */
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0, GPIO_PIN_SET);
  delay_us(2000);

  while (1)
  {
    one_step();
    steps++;

    /* a new reading is ready when DAT is low: read it without waiting */
    if (HAL_GPIO_ReadPin(GPIOF, GPIO_PIN_14) == GPIO_PIN_RESET && hx711_read(&value))
    {
      int32_t change = value - zero;
      last_reading = HAL_GetTick();
      print_grams("weight ", change);
      above = (change >= (int32_t)TARGET_GRAMS * COUNTS_PER_GRAM) ? above + 1U : 0U;
      if (above >= 2U)
      {
        break;
      }
    }
    if (HAL_GetTick() - last_reading > READY_TIMEOUT_MS)
    {
      why = "HX711 stopped answering";
      HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_SET);
      break;
    }
    if (HAL_GetTick() - started > MAX_FILL_MS)
    {
      why = "60 s without reaching the target: hopper empty or auger jammed?";
      HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_SET);
      break;
    }
  }

  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_SET);    /* EN high: motor off */
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0, GPIO_PIN_RESET);
  uart_print("STOP: ");
  uart_print(why);
  uart_print(", ");
  uart_print_number(steps);
  uart_print(" steps (");
  uart_print_number(steps / 32U);
  uart_print(" hundredths of a turn), ");
  uart_print_number((HAL_GetTick() - started) / 1000U);
  uart_print(" s\r\n");

  HAL_Delay(2000);                                        /* let the food settle */
  if (read_average(10, &value))
  {
    print_grams("FINAL weight ", value - zero);
  }
  uart_print("Press the blue button for a new fill\r\n");
}

int main(void)
{
  int32_t value;

  HAL_Init();
  SystemClock_Config();
  gpio_init();
  uart_init();

  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
  DWT->CYCCNT = 0;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

  uart_print("\r\nKibbly fill by weight: motor until ");
  uart_print_number(TARGET_GRAMS);
  uart_print(" g. Bowl on the scale, EMPTY.\r\n");
  HAL_Delay(400);
  take_zero();
  uart_print("Press the blue button to fill\r\n");

  while (1)
  {
    if (HAL_GPIO_ReadPin(GPIOC, GPIO_PIN_13) == GPIO_PIN_SET)
    {
      HAL_Delay(50);
      while (HAL_GPIO_ReadPin(GPIOC, GPIO_PIN_13) == GPIO_PIN_SET)
      {
      }
      fill();
      continue;
    }
    if (HAL_GPIO_ReadPin(GPIOF, GPIO_PIN_14) == GPIO_PIN_RESET && hx711_read(&value))
    {
      HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_7);
      print_grams("weight ", value - zero);
    }
  }
}

/* One 24 bit reading, channel A, gain 128. Returns 0 if the HX711 is not ready in time. */
static int hx711_read(int32_t *value)
{
  uint32_t data = 0;
  uint32_t started = HAL_GetTick();

  /* DAT goes low when a new reading is ready */
  while (HAL_GPIO_ReadPin(GPIOF, GPIO_PIN_14) == GPIO_PIN_SET)
  {
    if ((HAL_GetTick() - started) > READY_TIMEOUT_MS)
    {
      return 0;
    }
  }

  __disable_irq();                /* CLK must not stay high over 60 us, or the HX711 powers down */
  for (int i = 0; i < 24; i++)
  {
    HAL_GPIO_WritePin(GPIOE, GPIO_PIN_13, GPIO_PIN_SET);
    delay_us(1);
    data = (data << 1) | (HAL_GPIO_ReadPin(GPIOF, GPIO_PIN_14) == GPIO_PIN_SET ? 1U : 0U);
    HAL_GPIO_WritePin(GPIOE, GPIO_PIN_13, GPIO_PIN_RESET);
    delay_us(1);
  }
  /* 25th pulse: next reading on channel A with gain 128 */
  HAL_GPIO_WritePin(GPIOE, GPIO_PIN_13, GPIO_PIN_SET);
  delay_us(1);
  HAL_GPIO_WritePin(GPIOE, GPIO_PIN_13, GPIO_PIN_RESET);
  __enable_irq();

  /* the 24 bit value is signed: extend the sign to 32 bits */
  if (data & 0x800000U)
  {
    data |= 0xFF000000U;
  }
  *value = (int32_t)data;
  return 1;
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

  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_SET);                        /* motor EN high: off */
  HAL_GPIO_WritePin(GPIOE, GPIO_PIN_13, GPIO_PIN_RESET);                      /* CLK low: HX711 on */
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14, GPIO_PIN_RESET);

  g.Mode = GPIO_MODE_OUTPUT_PP;
  g.Pull = GPIO_NOPULL;
  g.Speed = GPIO_SPEED_FREQ_LOW;
  g.Pin = GPIO_PIN_15;                                                        /* motor EN */
  HAL_GPIO_Init(GPIOF, &g);
  g.Pin = GPIO_PIN_13;                                                        /* motor DIR */
  HAL_GPIO_Init(GPIOF, &g);
  g.Pin = GPIO_PIN_13 | GPIO_PIN_9;                                           /* HX711 CLK, motor STEP */
  HAL_GPIO_Init(GPIOE, &g);
  g.Pin = GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14;                              /* LD1, LD2, LD3 */
  HAL_GPIO_Init(GPIOB, &g);

  g.Mode = GPIO_MODE_INPUT;                                                   /* HX711 DAT */
  g.Pull = GPIO_PULLUP;                                                       /* reads "not ready" if the wire is missing */
  g.Pin = GPIO_PIN_14;
  HAL_GPIO_Init(GPIOF, &g);

  g.Mode = GPIO_MODE_INPUT;                                                   /* B1 blue button, pulled down on the board */
  g.Pull = GPIO_NOPULL;
  g.Pin = GPIO_PIN_13;
  HAL_GPIO_Init(GPIOC, &g);

  g.Mode = GPIO_MODE_AF_PP;                                                   /* PD8: USART3 TX to the ST-LINK */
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

static void uart_print_signed(int32_t value)
{
  if (value < 0)
  {
    uart_print("-");
    uart_print_number((uint32_t)(-(int64_t)value));
  }
  else
  {
    uart_print_number((uint32_t)value);
  }
}

/* 16 MHz from the internal HSI oscillator, as in the other tests */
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
