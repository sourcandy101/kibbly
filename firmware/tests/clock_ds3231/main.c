/*
 * Kibbly: clock test for circuit 8 (DS3231 real time clock on the I2C bus) (NOT TESTED on the board yet)
 *
 * Board: NUCLEO-F439ZI. Same project steps as firmware/tests/stepper_drv8825:
 * new STM32CubeIDE project for the board, answer "No" to "Initialize all
 * peripherals with their default Mode?", replace Core/Src/main.c with this file.
 *
 * Wiring (hardware/04_wiring_list.md, section 9):
 *   SCL  PB8 (D15)   DS3231 SCL
 *   SDA  PB9 (D14)   DS3231 SDA
 *   DS3231 VCC on the 3.3 V rail, GND on the GND rail, CR2032 coin cell in its holder
 *
 * What it does:
 *   1. Scans the I2C bus and lists every address that answers (DS3231 0x68, its EEPROM 0x57,
 *      the tank sensor 0x29 if wired).
 *   2. If the clock lost its time (oscillator stop flag set, for example a new board or an
 *      empty coin cell), sets it to the moment this file was compiled. FORCE_SET_TIME 1 sets it always.
 *   3. Prints the date, time and the clock's temperature every second on the ST-LINK
 *      virtual COM port, 115200 baud.
 * Test of the coin cell: unplug the USB, wait, plug it in again: the time must have kept running.
 *
 * The bus is driven by plain GPIO (open drain, about 50 kHz), so no I2C setting is needed
 * in the .ioc. The DS3231 board has its own pull up resistors.
 * LEDs: LD2 blue toggles every second, LD3 red = the clock does not answer.
 * The motor enable pin PF15 is held high so a motor still wired from circuit 1 stays off.
 */
#include "main.h"

#define FORCE_SET_TIME 0       /* 1: set the clock to the compile time at every start */
#define DS3231_ADDRESS 0x68U
#define HALF_BIT_US 10U        /* about 50 kHz: slow and robust on breadboard wires */

static void SystemClock_Config(void);
static void gpio_init(void);
static void uart_init(void);
static void uart_print(const char *text);
static void uart_print_number(uint32_t value);
static void uart_print_two(uint32_t value);
static void uart_print_hex(uint32_t value);
static void delay_us(uint32_t us);

static void i2c_recover(void);
static void i2c_start(void);
static void i2c_stop(void);
static int i2c_write_byte(uint8_t byte);
static uint8_t i2c_read_byte(int ack);
static int i2c_probe(uint8_t address);
static int ds3231_read(uint8_t reg, uint8_t *data, uint32_t length);
static int ds3231_write(uint8_t reg, const uint8_t *data, uint32_t length);
static int set_to_compile_time(void);

static uint8_t to_bcd(uint32_t value) { return (uint8_t)(((value / 10U) << 4) | (value % 10U)); }
static uint32_t from_bcd(uint8_t value) { return (uint32_t)((value >> 4) * 10U + (value & 0x0FU)); }

int main(void)
{
  uint8_t t[7];
  uint8_t status;
  uint8_t temperature[2];
  uint32_t found = 0;
  uint32_t last_second = 99;

  HAL_Init();
  SystemClock_Config();
  gpio_init();
  uart_init();

  CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
  DWT->CYCCNT = 0;
  DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

  uart_print("\r\nKibbly clock test: SCL PB8 (D15), SDA PB9 (D14)\r\n");
  i2c_recover();

  uart_print("I2C bus scan:");
  for (uint8_t a = 0x08; a < 0x78; a++)
  {
    if (i2c_probe(a))
    {
      found++;
      uart_print(" 0x");
      uart_print_hex(a);
      if (a == 0x68) uart_print(" (DS3231 clock)");
      else if (a == 0x57) uart_print(" (EEPROM on the clock board)");
      else if (a == 0x29) uart_print(" (VL53L0X tank sensor)");
    }
  }
  uart_print(found ? "\r\n" : " nothing answers: check VCC (3.3 V), GND, SCL on D15 and SDA on D14\r\n");

  if (!i2c_probe(DS3231_ADDRESS))
  {
    uart_print("The clock does not answer at 0x68. Fix the wiring and press RESET.\r\n");
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_SET);
    while (1)
    {
    }
  }

  if (ds3231_read(0x0F, &status, 1) && ((status & 0x80U) || FORCE_SET_TIME))
  {
    uart_print((status & 0x80U) ? "The clock had lost its time (new board or no coin cell): " : "FORCE_SET_TIME: ");
    if (set_to_compile_time())
    {
      uart_print("set to the compile time " __DATE__ " " __TIME__ "\r\n");
    }
    else
    {
      uart_print("could not write the time\r\n");
    }
  }
  else
  {
    uart_print("The clock kept its time: not changed\r\n");
  }

  while (1)
  {
    if (!ds3231_read(0x00, t, 7))
    {
      HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_SET);
      uart_print("Read failed: check the wires\r\n");
      HAL_Delay(1000);
      i2c_recover();
      continue;
    }
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_14, GPIO_PIN_RESET);

    uint32_t second = from_bcd(t[0] & 0x7FU);
    if (second != last_second)
    {
      last_second = second;
      HAL_GPIO_TogglePin(GPIOB, GPIO_PIN_7);

      uart_print("20");
      uart_print_two(from_bcd(t[6]));
      uart_print("-");
      uart_print_two(from_bcd(t[5] & 0x1FU));
      uart_print("-");
      uart_print_two(from_bcd(t[4] & 0x3FU));
      uart_print(" ");
      uart_print_two(from_bcd(t[2] & 0x3FU));
      uart_print(":");
      uart_print_two(from_bcd(t[1] & 0x7FU));
      uart_print(":");
      uart_print_two(second);

      if (ds3231_read(0x11, temperature, 2))
      {
        int32_t quarters = ((int32_t)(int8_t)temperature[0] * 4) + (temperature[1] >> 6);
        uart_print("  clock temperature ");
        if (quarters < 0)
        {
          uart_print("-");
          quarters = -quarters;
        }
        uart_print_number((uint32_t)quarters / 4U);
        uart_print(".");
        uart_print_two(((uint32_t)quarters % 4U) * 25U);
        uart_print(" C");
      }
      uart_print("\r\n");
    }
    HAL_Delay(100);
  }
}

/* Sets the clock to __DATE__ and __TIME__ (for example "Dec 17 2026" and "14:03:22") and clears the stop flag */
static int set_to_compile_time(void)
{
  static const char months[] = "JanFebMarAprMayJunJulAugSepOctNovDec";
  const char *d = __DATE__;
  const char *h = __TIME__;
  uint32_t month = 1;
  uint8_t t[7];
  uint8_t status;

  for (uint32_t m = 0; m < 12U; m++)
  {
    if (d[0] == months[m * 3U] && d[1] == months[m * 3U + 1U] && d[2] == months[m * 3U + 2U])
    {
      month = m + 1U;
    }
  }
  uint32_t day = (uint32_t)((d[4] == ' ' ? 0 : d[4] - '0') * 10 + (d[5] - '0'));
  uint32_t year = (uint32_t)((d[9] - '0') * 10 + (d[10] - '0'));

  /* day of the week, 1 = Monday, from Sakamoto's method */
  static const uint8_t offsets[] = {0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4};
  uint32_t y = 2000U + year - (month < 3U ? 1U : 0U);
  uint32_t weekday = (y + y / 4U - y / 100U + y / 400U + offsets[month - 1U] + day) % 7U;  /* 0 = Sunday */

  t[0] = to_bcd((uint32_t)((h[6] - '0') * 10 + (h[7] - '0')));
  t[1] = to_bcd((uint32_t)((h[3] - '0') * 10 + (h[4] - '0')));
  t[2] = to_bcd((uint32_t)((h[0] - '0') * 10 + (h[1] - '0')));   /* 24 hour mode */
  t[3] = (uint8_t)(weekday == 0U ? 7U : weekday);
  t[4] = to_bcd(day);
  t[5] = to_bcd(month);
  t[6] = to_bcd(year);

  if (!ds3231_write(0x00, t, 7))
  {
    return 0;
  }
  if (ds3231_read(0x0F, &status, 1))
  {
    status &= (uint8_t)~0x80U;   /* clear the oscillator stop flag: the time is valid again */
    ds3231_write(0x0F, &status, 1);
  }
  return 1;
}

/* I2C by plain GPIO. A line is released (high through the pull ups) or pulled low. */
#define SCL_HIGH() HAL_GPIO_WritePin(GPIOB, GPIO_PIN_8, GPIO_PIN_SET)
#define SCL_LOW()  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_8, GPIO_PIN_RESET)
#define SDA_HIGH() HAL_GPIO_WritePin(GPIOB, GPIO_PIN_9, GPIO_PIN_SET)
#define SDA_LOW()  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_9, GPIO_PIN_RESET)
#define SDA_READ() (HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_9) == GPIO_PIN_SET)

/* Nine clock pulses free a device that was stopped in the middle of a byte */
static void i2c_recover(void)
{
  SDA_HIGH();
  for (int i = 0; i < 9; i++)
  {
    SCL_LOW();
    delay_us(HALF_BIT_US);
    SCL_HIGH();
    delay_us(HALF_BIT_US);
  }
  i2c_stop();
}

static void i2c_start(void)
{
  SDA_HIGH();
  SCL_HIGH();
  delay_us(HALF_BIT_US);
  SDA_LOW();
  delay_us(HALF_BIT_US);
  SCL_LOW();
}

static void i2c_stop(void)
{
  SDA_LOW();
  delay_us(HALF_BIT_US);
  SCL_HIGH();
  delay_us(HALF_BIT_US);
  SDA_HIGH();
  delay_us(HALF_BIT_US);
}

/* Returns 1 when the device answered with an acknowledge */
static int i2c_write_byte(uint8_t byte)
{
  for (int i = 7; i >= 0; i--)
  {
    if (byte & (1U << i)) SDA_HIGH(); else SDA_LOW();
    delay_us(HALF_BIT_US);
    SCL_HIGH();
    delay_us(HALF_BIT_US);
    SCL_LOW();
  }
  SDA_HIGH();
  delay_us(HALF_BIT_US);
  SCL_HIGH();
  delay_us(HALF_BIT_US);
  int ack = !SDA_READ();
  SCL_LOW();
  return ack;
}

static uint8_t i2c_read_byte(int ack)
{
  uint8_t byte = 0;
  SDA_HIGH();
  for (int i = 0; i < 8; i++)
  {
    delay_us(HALF_BIT_US);
    SCL_HIGH();
    delay_us(HALF_BIT_US);
    byte = (uint8_t)((byte << 1) | (SDA_READ() ? 1U : 0U));
    SCL_LOW();
  }
  if (ack) SDA_LOW(); else SDA_HIGH();
  delay_us(HALF_BIT_US);
  SCL_HIGH();
  delay_us(HALF_BIT_US);
  SCL_LOW();
  SDA_HIGH();
  return byte;
}

static int i2c_probe(uint8_t address)
{
  i2c_start();
  int ack = i2c_write_byte((uint8_t)(address << 1));
  i2c_stop();
  return ack;
}

static int ds3231_read(uint8_t reg, uint8_t *data, uint32_t length)
{
  i2c_start();
  if (!i2c_write_byte((uint8_t)(DS3231_ADDRESS << 1)) || !i2c_write_byte(reg))
  {
    i2c_stop();
    return 0;
  }
  i2c_start();
  if (!i2c_write_byte((uint8_t)((DS3231_ADDRESS << 1) | 1U)))
  {
    i2c_stop();
    return 0;
  }
  for (uint32_t i = 0; i < length; i++)
  {
    data[i] = i2c_read_byte(i + 1U < length);
  }
  i2c_stop();
  return 1;
}

static int ds3231_write(uint8_t reg, const uint8_t *data, uint32_t length)
{
  i2c_start();
  if (!i2c_write_byte((uint8_t)(DS3231_ADDRESS << 1)) || !i2c_write_byte(reg))
  {
    i2c_stop();
    return 0;
  }
  for (uint32_t i = 0; i < length; i++)
  {
    if (!i2c_write_byte(data[i]))
    {
      i2c_stop();
      return 0;
    }
  }
  i2c_stop();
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
  __HAL_RCC_GPIOF_CLK_ENABLE();

  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_SET);                        /* motor EN high: off */
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_8 | GPIO_PIN_9, GPIO_PIN_SET);            /* bus lines released */
  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14, GPIO_PIN_RESET);

  g.Mode = GPIO_MODE_OUTPUT_PP;
  g.Pull = GPIO_NOPULL;
  g.Speed = GPIO_SPEED_FREQ_LOW;
  g.Pin = GPIO_PIN_15;                                                        /* motor EN */
  HAL_GPIO_Init(GPIOF, &g);
  g.Pin = GPIO_PIN_0 | GPIO_PIN_7 | GPIO_PIN_14;                              /* LD1, LD2, LD3 */
  HAL_GPIO_Init(GPIOB, &g);

  g.Mode = GPIO_MODE_OUTPUT_OD;                                               /* SCL, SDA: open drain */
  g.Pull = GPIO_PULLUP;                                                       /* backup to the board's pull ups */
  g.Pin = GPIO_PIN_8 | GPIO_PIN_9;
  HAL_GPIO_Init(GPIOB, &g);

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

static void uart_print_two(uint32_t value)
{
  char text[3] = { (char)('0' + (value / 10U) % 10U), (char)('0' + value % 10U), '\0' };
  uart_print(text);
}

static void uart_print_hex(uint32_t value)
{
  static const char hex[] = "0123456789ABCDEF";
  char text[3] = { hex[(value >> 4) & 0xFU], hex[value & 0xFU], '\0' };
  uart_print(text);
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
