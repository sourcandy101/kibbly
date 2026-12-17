/*
 * Kibbly: load cell test for circuit 2 (5 kg load cell and HX711)
 *
 * Board: NUCLEO-F439ZI. Same project steps as firmware/tests/stepper_drv8825:
 * new STM32CubeIDE project for the board, answer "No" to "Initialize all
 * peripherals with their default Mode?", replace Core/Src/main.c with this file.
 *
 * Wiring (hardware/04_wiring_list.md, section 7):
 *   DAT  PF14 (D4)   HX711 DAT (also called DT or DOUT)
 *   CLK  PE13 (D3)   HX711 CLK (also called SCK)
 *   HX711 VCC on the 3.3 V rail, GND on the GND rail
 *
 * What it does:
 *   1. At start, with the scale EMPTY, averages TARE_READINGS readings: that is the zero.
 *   2. Then prints every reading (about ten a second) on the ST-LINK virtual COM port,
 *      115200 baud: the raw value, the change from the zero, and grams once
 *      COUNTS_PER_GRAM is set.
 *   3. LD2 (blue) toggles at every reading; LD3 (red) is on when the HX711 does not answer.
 *
 * Calibration: put a known weight on the scale, note the change, then
 * COUNTS_PER_GRAM = change / weight in grams. Set it below and load the program again.
 * The motor enable pin PF15 is held high so a motor still wired from circuit 1 stays off.
 */
#include "main.h"

#define COUNTS_PER_GRAM 368     /* measured 17 Dec 2026: 280 g gave 103 150 counts */
#define TARE_READINGS 10U       /* about 1 s of readings for the zero */
#define READY_TIMEOUT_MS 500U   /* the HX711 gives a reading every 100 ms; 500 ms without one is a fault */

/* Last result, also readable through the debugger */
volatile struct
{
  uint32_t count;
  int32_t raw;
  int32_t zero;
  int32_t change;
  uint32_t faults;
} scale;

static void SystemClock_Config(void);
static void gpio_init(void);
static void uart_init(void);
static void uart_print(const char *text);
static void uart_print_number(uint32_t value);
static void uart_print_signed(int32_t value);
static void delay_us(uint32_t us);
static int hx711_read(int32_t *value);

int main(void)
{
  int64_t sum = 0;
  uint32_t got = 0;
  int32_t value;

  HAL_Init();
  SystemClock_Config();
  gpio_init();
  uart_init();

  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
  DWT->CYCCNT = 0;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

  uart_print("\r\nKibbly load cell test: DAT PF14 (D4), CLK PE13 (D3)\r\n");
  uart_print("Taking the zero: keep the scale EMPTY\r\n");

  HAL_Delay(400);                 /* the HX711 needs about 400 ms after power up to settle */
  while (got < TARE_READINGS)
  {
    if (hx711_read(&value))
    {
      sum += value;
      got++;
    }
    else
    {
      uart_print("HX711 not answering: check VCC (3.3 V), GND, DAT on D4 and CLK on D3\r\n");
      HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_SET);
    }
  }
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_RESET);
  scale.zero = (int32_t)(sum / (int64_t)TARE_READINGS);
  uart_print("Zero = ");
  uart_print_signed(scale.zero);
  uart_print(". Now put weight on the scale.\r\n");

  while (1)
  {
    if (!hx711_read(&value))
    {
      scale.faults++;
      HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_SET);
      uart_print("HX711 not answering: check VCC (3.3 V), GND, DAT on D4 and CLK on D3\r\n");
      continue;
    }
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_RESET);
    HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_7);

    scale.count++;
    scale.raw = value;
    scale.change = value - scale.zero;

    uart_print("#");
    uart_print_number(scale.count);
    uart_print("  raw ");
    uart_print_signed(value);
    uart_print("  change ");
    uart_print_signed(scale.change);
#if COUNTS_PER_GRAM != 0
    {
      int32_t tenths = (int32_t)(((int64_t)scale.change * 10) / COUNTS_PER_GRAM);
      int32_t whole = tenths / 10;
      int32_t part = tenths % 10;
      uart_print("  weight ");
      if (tenths < 0)
      {
        uart_print("-");
        whole = -whole;
        part = -part;
      }
      uart_print_number((uint32_t)whole);
      uart_print(".");
      uart_print_number((uint32_t)part);
      uart_print(" g");
    }
#endif
    if (value == 8388607 || value == -8388608)
    {
      uart_print("  AT THE LIMIT: check the 4 load cell wires (E+, E-, A+, A-)");
    }
    uart_print("\r\n");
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
  g.Pin = GPIO_PIN_13;                                                        /* HX711 CLK */
  HAL_GPIO_Init(GPIOE, &g);
  g.Pin = GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14;                              /* LD1, LD2, LD3 */
  HAL_GPIO_Init(GPIOB, &g);

  g.Mode = GPIO_MODE_INPUT;                                                   /* HX711 DAT */
  g.Pull = GPIO_PULLUP;                                                       /* reads "not ready" if the wire is missing */
  g.Pin = GPIO_PIN_14;
  HAL_GPIO_Init(GPIOF, &g);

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
