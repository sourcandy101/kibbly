/*
 * Kibbly: button and LED test for circuit 10 (NOT TESTED on the board yet)
 *
 * Board: NUCLEO-F439ZI. Same project steps as firmware/tests/stepper_drv8825:
 * new STM32CubeIDE project for the board, answer "No" to "Initialize all
 * peripherals with their default Mode?", replace Core/Src/main.c with this file.
 *
 * Wiring (hardware/04_wiring_list.md, section 12):
 *   Button  PF12 (D8, CN7 pin 20) to one terminal, other terminal to GND.
 *           Internal pull up: free = 3.3 V, pressed = 0 V. No resistor, no capacitor.
 *   LED     PG14 (D1, CN10 pin 14), 330 ohm, LED long leg, LED short leg to GND.
 *
 * What it does (ST-LINK virtual COM port, 115200 baud):
 *   1. The LED blinks once per second.
 *   2. Every press prints one line: "press 1", "press 2", ... (50 ms debounce).
 *   3. When no press comes for 1 s, the group of presses is judged:
 *        2 presses (within 2 s)  gives "PAIRING"   (LED blinks fast for 5 s)
 *        5 presses               gives "RESET"     (LED flashes 3 times)
 *        other counts            gives "no action"
 *   4. Held 3 s                  gives "SHUT DOWN" (LED off for 3 s), once per hold.
 * LD1 green copies the button: on while pressed. The motor enable pin PF15 is held high.
 */
#include "main.h"

#define DEBOUNCE_MS 50U
#define GROUP_END_MS 1000U     /* quiet time that ends a group of presses */
#define PAIR_WINDOW_MS 2000U   /* the 2 presses of a pairing must fit in this time */
#define HOLD_MS 3000U

typedef struct
{
  volatile uint32_t presses_total;
  volatile uint32_t group_count;
  volatile uint32_t pressed;        /* debounced state: 1 pressed */
  volatile uint32_t raw_level;      /* PF12 pin level: 1 high (free), 0 low (pressed) */
  volatile uint32_t bounces;        /* raw changes ignored by the debounce */
} button_state_t;

button_state_t button;

typedef enum { LED_NORMAL, LED_PAIRING, LED_RESET, LED_OFF } led_mode_t;

static void SystemClock_Config(void);
static void gpio_init(void);
static void uart_init(void);
static void uart_print(const char *text);
static void uart_print_number(uint32_t value);
static void led_set(int on);

int main(void)
{
  uint32_t last_raw;
  uint32_t raw_changed_at;
  uint32_t press_started = 0;
  uint32_t last_release = 0;
  uint32_t group_first_press = 0;
  int hold_reported = 0;
  led_mode_t led_mode = LED_NORMAL;
  uint32_t led_mode_started = 0;

  HAL_Init();
  SystemClock_Config();
  gpio_init();
  uart_init();

  uart_print("\r\nKibbly button and LED test: button PF12 (D8), LED PG14 (D1)\r\n");
  last_raw = HAL_GPIO_ReadPin(GPIOF, GPIO_PIN_12);
  raw_changed_at = HAL_GetTick();
  button.raw_level = last_raw;
  if (last_raw)
  {
    uart_print("Button reads free (3.3 V): good. Press it.\r\n");
  }
  else
  {
    uart_print("Button reads PRESSED at start (0 V): check that PF12 is not wired straight to GND\r\n");
  }
  uart_print("LED blinks once per second.\r\n");

  while (1)
  {
    uint32_t now = HAL_GetTick();
    uint32_t raw = HAL_GPIO_ReadPin(GPIOF, GPIO_PIN_12);
    button.raw_level = raw;

    /* debounce: the new level must hold for DEBOUNCE_MS */
    if (raw != last_raw)
    {
      if ((now - raw_changed_at) < DEBOUNCE_MS)
      {
        button.bounces++;
      }
      last_raw = raw;
      raw_changed_at = now;
    }
    if ((now - raw_changed_at) >= DEBOUNCE_MS)
    {
      uint32_t pressed_now = raw ? 0U : 1U;
      if (pressed_now && !button.pressed)
      {
        button.pressed = 1;
        press_started = now;
        hold_reported = 0;
        button.presses_total++;
        if (button.group_count == 0U)
        {
          group_first_press = now;
        }
        button.group_count++;
        uart_print("press ");
        uart_print_number(button.group_count);
        uart_print("\r\n");
      }
      else if (!pressed_now && button.pressed)
      {
        button.pressed = 0;
        last_release = now;
      }
    }
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0, button.pressed ? GPIO_PIN_SET : GPIO_PIN_RESET);

    /* long hold */
    if (button.pressed && !hold_reported && (now - press_started) >= HOLD_MS)
    {
      hold_reported = 1;
      button.group_count = 0;       /* a hold is not part of a press count */
      uart_print("HELD 3 s: SHUT DOWN\r\n");
      led_mode = LED_OFF;
      led_mode_started = now;
    }

    /* end of a group of presses */
    if (!button.pressed && button.group_count > 0U && (now - last_release) >= GROUP_END_MS)
    {
      uint32_t span = last_release - group_first_press;
      uart_print("  ");
      uart_print_number(button.group_count);
      uart_print(button.group_count == 1U ? " press" : " presses");
      if (button.group_count == 2U && span <= PAIR_WINDOW_MS)
      {
        uart_print(": PAIRING\r\n");
        led_mode = LED_PAIRING;
        led_mode_started = now;
      }
      else if (button.group_count == 5U)
      {
        uart_print(": RESET\r\n");
        led_mode = LED_RESET;
        led_mode_started = now;
      }
      else if (button.group_count == 2U)
      {
        uart_print(" but slower than 2 s: no action\r\n");
      }
      else
      {
        uart_print(": no action\r\n");
      }
      button.group_count = 0;
    }

    /* LED */
    switch (led_mode)
    {
      case LED_PAIRING:                                       /* fast blink for 5 s */
        led_set(((now - led_mode_started) / 125U) % 2U == 0U);
        if ((now - led_mode_started) >= 5000U) { led_mode = LED_NORMAL; }
        break;
      case LED_RESET:                                         /* 3 flashes */
        led_set(((now - led_mode_started) / 200U) % 2U == 0U);
        if ((now - led_mode_started) >= 1200U) { led_mode = LED_NORMAL; }
        break;
      case LED_OFF:                                           /* dark for 3 s */
        led_set(0);
        if ((now - led_mode_started) >= 3000U) { led_mode = LED_NORMAL; }
        break;
      default:                                                /* once per second */
        led_set((now % 1000U) < 500U);
        break;
    }

    HAL_Delay(1);
  }
}

static void led_set(int on)
{
  HAL_GPIO_WritePin(GPIOG, GPIO_PIN_14, on ? GPIO_PIN_SET : GPIO_PIN_RESET);
}

static void gpio_init(void)
{
  GPIO_InitTypeDef g = {0};

  __HAL_RCC_GPIOB_CLK_ENABLE();
  __HAL_RCC_GPIOD_CLK_ENABLE();
  __HAL_RCC_GPIOF_CLK_ENABLE();
  __HAL_RCC_GPIOG_CLK_ENABLE();

  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_SET);                        /* motor EN high: off */
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14, GPIO_PIN_RESET);
  HAL_GPIO_WritePin(GPIOG, GPIO_PIN_14, GPIO_PIN_RESET);

  g.Mode = GPIO_MODE_OUTPUT_PP;
  g.Pull = GPIO_NOPULL;
  g.Speed = GPIO_SPEED_FREQ_LOW;
  g.Pin = GPIO_PIN_15;                                                        /* motor EN */
  HAL_GPIO_Init(GPIOF, &g);
  g.Pin = GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14;                              /* LD1, LD2, LD3 */
  HAL_GPIO_Init(GPIOB, &g);
  g.Pin = GPIO_PIN_14;                                                        /* status LED */
  HAL_GPIO_Init(GPIOG, &g);

  g.Mode = GPIO_MODE_INPUT;                                                   /* button */
  g.Pull = GPIO_PULLUP;
  g.Pin = GPIO_PIN_12;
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
