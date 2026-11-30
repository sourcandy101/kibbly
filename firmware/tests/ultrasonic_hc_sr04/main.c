/*
 * Kibbly: ultrasonic sensor test for circuit 3 (HC-SR04)
 *
 * Board: NUCLEO-F439ZI. Same project steps as firmware/tests/stepper_drv8825:
 * new STM32CubeIDE project for the board, answer "No" to "Initialize all
 * peripherals with their default Mode?", replace Core/Src/main.c with this file.
 *
 * Wiring (hardware/04_wiring_list.md, section 8):
 *   TRIG  PD14 (D10, CN7)   sensor Trig through column 25
 *   ECHO  PD15 (D9, CN7)    sensor Echo through the 1 kohm and 2 kohm divider, column 26 bottom half
 *
 * What it does, ten times a second:
 *   1. a 10 us pulse on TRIG, then times the ECHO pulse: distance in cm = microseconds / 58
 *   2. prints one line on the ST-LINK virtual COM port, 115200 baud
 *   3. LD1 (green) on when something is closer than 40 cm (animal present)
 *      LD2 (blue) toggles after every measurement (the program runs)
 *      LD3 (red) on when no echo comes back (check the wiring)
 * The motor enable pin PF15 is held high so a motor still wired from circuit 1 stays off.
 */
#include "main.h"

#define PRESENCE_CM 40U
#define WAIT_RISE_US 30000U   /* echo must start within 30 ms of the trigger */
#define WAIT_FALL_US 40000U   /* the sensor ends a pulse after about 38 ms when nothing is in range */
#define PERIOD_MS 100U        /* at least 60 ms between measurements so old echoes die out */

enum { SONAR_OK = 0, SONAR_NO_ECHO = 1, SONAR_ECHO_STUCK_HIGH = 2, SONAR_OUT_OF_RANGE = 3 };

/* Last result, also readable through the debugger */
volatile struct
{
  uint32_t count;
  uint32_t status;
  uint32_t echo_us;
  uint32_t distance_mm;
} sonar;

static void SystemClock_Config(void);
static void gpio_init(void);
static void uart_init(void);
static void uart_print(const char *text);
static void uart_print_number(uint32_t value);
static uint32_t micros(void);
static void delay_us(uint32_t us);
static uint32_t measure(uint32_t *echo_us);

int main(void)
{
  HAL_Init();
  SystemClock_Config();
  gpio_init();
  uart_init();

  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
  DWT->CYCCNT = 0;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

  uart_print("\r\nKibbly ultrasonic test: Trig PD14 (D10), Echo PD15 (D9)\r\n");

  while (1)
  {
    uint32_t started = HAL_GetTick();
    uint32_t echo_us = 0;
    uint32_t status = measure(&echo_us);
    uint32_t distance_mm = (status == SONAR_OK) ? (echo_us * 10U) / 58U : 0U;
    int present = (status == SONAR_OK) && (distance_mm < PRESENCE_CM * 10U);

    sonar.status = status;
    sonar.echo_us = echo_us;
    sonar.distance_mm = distance_mm;
    sonar.count++;

    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0, present ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, (status == SONAR_NO_ECHO || status == SONAR_ECHO_STUCK_HIGH) ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_7);

    uart_print("#");
    uart_print_number(sonar.count);
    switch (status)
    {
      case SONAR_OK:
        uart_print("  distance ");
        uart_print_number(distance_mm / 10U);
        uart_print(".");
        uart_print_number(distance_mm % 10U);
        uart_print(" cm  echo ");
        uart_print_number(echo_us);
        uart_print(present ? " us  ANIMAL PRESENT\r\n" : " us  clear\r\n");
        break;
      case SONAR_NO_ECHO:
        uart_print("  no echo: check Echo wiring, the divider and 5 V on VCC\r\n");
        break;
      case SONAR_ECHO_STUCK_HIGH:
        uart_print("  echo stays high: check the divider and GND\r\n");
        break;
      default:
        uart_print("  nothing in range (over 4 m, or the sound went off to the side)\r\n");
        break;
    }

    while ((HAL_GetTick() - started) < PERIOD_MS)
    {
    }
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

  t = micros();
  while (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_RESET)
  {
    if ((micros() - t) > WAIT_RISE_US)
    {
      return SONAR_NO_ECHO;
    }
  }

  t = micros();
  while (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_SET)
  {
    if ((micros() - t) > WAIT_FALL_US)
    {
      return SONAR_ECHO_STUCK_HIGH;
    }
  }
  *echo_us = micros() - t;

  return (*echo_us > 25000U) ? SONAR_OUT_OF_RANGE : SONAR_OK;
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
  __HAL_RCC_GPIOD_CLK_ENABLE();
  __HAL_RCC_GPIOF_CLK_ENABLE();

  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_SET);                        /* motor EN high: off */
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);                      /* TRIG low */
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14, GPIO_PIN_RESET);

  g.Mode = GPIO_MODE_OUTPUT_PP;
  g.Pull = GPIO_NOPULL;
  g.Speed = GPIO_SPEED_FREQ_LOW;
  g.Pin = GPIO_PIN_15;
  HAL_GPIO_Init(GPIOF, &g);
  g.Pin = GPIO_PIN_14;
  HAL_GPIO_Init(GPIOD, &g);
  g.Pin = GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14;                              /* LD1, LD2, LD3 */
  HAL_GPIO_Init(GPIOB, &g);

  g.Mode = GPIO_MODE_INPUT;                                                   /* ECHO: the 2 kohm holds it low */
  g.Pin = GPIO_PIN_15;
  HAL_GPIO_Init(GPIOD, &g);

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
