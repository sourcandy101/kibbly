"""Report text, part 2: analysis, design, performance, tests, conclusion, appendices."""
from doc import chapter, section, sub, fig, img, table, code, unnumbered
import figures as F
import os

K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))


def part2():
    h = []
    a = h.append
    # ------------------------------------------------------------ Chapter 6
    a(chapter("Analysis Modeling"))
    a("""<p>Analysis modeling describes how the system behaves before deciding how the software is split into tasks
[1, ch. 7 to 9]. Kibbly's behavior is <b>state dependent</b>: the same event (a dog at the bowl) leads to different
actions depending on the state of the meal. It is therefore captured first by a state machine, then by the objects
that take part, then by interaction diagrams derived from the use cases.</p>""")
    a(section("State Machine of the Implemented Feeder"))
    a("""<p>Figure 6.1 is the state machine of the program that runs on the STM32 today
(<code>firmware/stm32_feeder_demo/main.c</code>). It was derived from the Serve Meal use case, following the
method of [1, sec. 7.8]: each step of the main and alternative sequences becomes a state or a transition. The
meal data (meal index, grams served, unknown dog portion given) is kept in variables, so the state machine stays
flat and readable.</p>""")
    a(fig(F.state_machine(), "State machine of the feeder control as implemented on 17 December 2026."))
    a(table("Events, guards and actions of the implemented state machine", ["Transition", "Event [guard]", "Action"], [
        ["Starting → Watching", "camera answered PING, or 12 tries of 2 s", "new_day(): meal index 0, grams 0"],
        ["Watching → Asking Camera", "distance < 250 mm held for 300 ms", "send PRESENT to the monitor"],
        ["Asking Camera → Dispensing", "DOG line with action serve [a meal is running]", "FEED line, green LED"],
        ["Dispensing → Rechecking", "3200 steps done", "EN high, STOP line, served += 20 g"],
        ["Rechecking → Asking Camera", "animal closer than 300 mm [served < 60 g]", "none"],
        ["Rechecking → Waiting Clear", "[served = 60 g]", "meal_done(): next dog's meal"],
        ["Rechecking → Watching", "no animal in 3 samples", "INFO: the meal goes on at the next visit"],
        ["Asking Camera → Waiting Clear", "block, or unknown_portion", "red LED, or 800 steps once per meal"],
        ["Asking Camera → Asking Camera", "wait [tries < 3]", "new photo after 2 s"],
        ["Asking Camera → Watching", "nothing, or no answer in 12 s", "pause 2 s, or red LED blinks 5 s"],
        ["Waiting Clear → Watching", "farther than 300 mm for 1.5 s, or 8 s passed", "INFO: bowl clear"],
        ["Watching (internal)", "blue button B1 pressed", "new_day()"],
    ], widths=["27%", "40%", "33%"], small=True))
    a(section("Target State Machine"))
    a("""<p>The final feeder adds the schedule, the scale and the offline mode. Figure 6.2 shows the target state machine
from the system architecture document. Compared with the demo it adds the meal clock (Idle and CheckTank), the call
(Calling), the jam check after each burst (JamAlert), the settling time to weigh what was eaten (Settling) and the
meal log (Logging).</p>""")
    a(fig(F.state_machine_target(), "Target state machine of the final feeder."))
    a(section("Object and Class Structuring"))
    a("""<p>Applying the structuring criteria of [1, ch. 8] to the firmware gives the objects of Figure 6.3. Boundary
objects interface to the devices (input, output and proxy), entity objects hold data, one state dependent control
object executes the state machine, and a timer object gives time. In the C firmware each object is a group of
functions and static variables in one file, which keeps the information hiding of the design without a C++ runtime.</p>""")
    a(fig(F.classes(), "Software objects of the feeder control and the functions that implement them."))
    a(table("Object structuring categories", ["Object", "Category [1, ch. 8]", "Implemented by"], [
        ["PresenceSensorInput", "«input» boundary", "distance_mm(), still_present(), wait_until_clear()"],
        ["ButtonInput", "«input» boundary", "polling of PC13 in the main loop"],
        ["CameraLinkProxy", "«proxy» boundary", "ask_camera(), link_check(), read_line() on USART6"],
        ["MotorOutput", "«output» boundary", "dispense(steps, why)"],
        ["StatusLedOutput", "«output» boundary", "led(pin, on)"],
        ["MonitorOutput", "«output» boundary", "put(), print_number() on USART3"],
        ["MealPlan", "«entity»", "MEAL_ORDER, MEAL_GRAMS, BURST_STEPS, BURST_GRAMS"],
        ["MealProgress", "«entity»", "meal_index, served_grams, unknown_given, motor_position"],
        ["FeederControl", "«state dependent control»", "main loop, visit(), meal_done(), new_day()"],
        ["Timebase", "«timer»", "SysTick (HAL_GetTick, 1 ms), DWT cycle counter (micros, delay_us)"],
    ], widths=["24%", "26%", "50%"], small=True))
    a(section("Dynamic Interaction Modeling"))
    a("""<p>The sequence diagrams realize the use cases with the objects above [1, ch. 9]. Figure 6.4 shows the main
sequence of Serve Meal with the times measured on the real hardware; Figure 6.5 groups the alternative sequences in
one «alt» combined fragment.</p>""")
    a(fig(F.seq_serve(), "Sequence diagram of the Serve Meal main sequence."))
    a(fig(F.seq_alt(), "Alternative sequences of Serve Meal."))
    a(section("Decision at the Bowl"))
    a("""<p>The decision itself is taken by the AI server, with fixed thresholds chosen on calibration data and
measured on separate test dogs (Section 10.4). Figure 6.6 is the activity that turns a photo into one of the actions.
A refused dog is not a failure: nothing is served and the feeder looks again. The thresholds therefore favor
waiting over feeding the wrong dog.</p>""")
    a(fig(F.activity(), "Activity diagram of the decision at the bowl."))

    # ------------------------------------------------------------ Chapter 7
    a(chapter("Design Modeling: Software Architecture"))
    a(section("Distributed Architecture and Deployment"))
    a("""<p>The software is distributed over four kinds of nodes (Figure 7.1). This follows the Centralized Control
pattern [1, ch. 11] on the feeder (the STM32 controls everything local) and a Client/Service pattern between the
feeder and the AI server (the ESP32-CAM is the client, the server answers each request).</p>""")
    a(fig(F.deployment(), "Deployment diagram of the Kibbly software."))
    a(section("Concurrency in the Prototype: a Cyclic Executive"))
    a("""<p>The prototype firmware is bare metal, without an RTOS. The six logical tasks found in the analysis
(presence input, button input, camera link, feeder control, motor output, monitor output) are merged into one
periodic main loop, which Gomaa calls <b>task inversion</b> [1, sec. 13.7]. This is a valid design for a first
version: it is easy to test and to read, and every timing value is visible in the code. Its cost, studied in
Chapter 9, is that a long action (a 4 s burst, a 12 s camera wait) blocks every other activity.</p>""")
    a(fig(F.tasks_now(), "Concurrency of the prototype: one cyclic executive."))
    a(section("Target Concurrent Task Architecture"))
    a("""<p>For the final feeder, the task structuring criteria of [1, ch. 13] give seven tasks (Figure 7.3), to be run
under FreeRTOS. Inputs with a steady rate become periodic input tasks, the button and the camera link become event
driven tasks woken by interrupts, the feeder control becomes a demand driven state dependent task that waits on one
event queue, and the motor becomes an output task whose pulses are made by the TIM1 timer in hardware, so they never
jitter. Priorities follow the rate monotonic rule (Section 9.6).</p>""")
    a(fig(F.tasks_target(), "Target task architecture with message communication."))
    a(section("Board to Board Protocol"))
    a("""<p>The STM32 and the ESP32-CAM exchange short text lines on a UART at 115200 baud, 8N1. Text was chosen over a
binary format on purpose: every message can be watched and typed by hand in a serial monitor during tests, and a
line protocol needs no framing beyond the newline. Every DOG answer is confirmed with OK so that a lost line is
noticed. The complete list is in Appendix B.</p>""")
    a(table("Messages used by the demo", ["Direction", "Line", "Meaning"], [
        ["STM32 → ESP32-CAM", "PING", "Is the camera there? Answer OK"],
        ["STM32 → ESP32-CAM", "PHOTO,biscuit", "Animal at the bowl during Biscuit's meal; answer OK at once"],
        ["ESP32-CAM → STM32", "DOG,biscuit,86,serve", "Who, confidence in %, action"],
        ["STM32 → ESP32-CAM", "OK", "DOG line received"],
        ["ESP32-CAM → STM32", "DOG,error,0,error", "No answer: WiFi down, server off or camera failed"],
    ], widths=["24%", "28%", "48%"]))
    a(table("Actions the STM32 can receive and what it does", ["Action", "Meaning", "STM32 behavior"], [
        ["serve", "The meal's dog", "One burst, then check again"],
        ["block", "Another home dog, or no meal running", "No food, red LED until the bowl is clear"],
        ["unknown_portion", "A dog the feeder does not know", "800 steps (about 5 g), once per meal"],
        ["wait", "Unsure between two dogs", "New photo after 2 s, at most 3 tries"],
        ["nothing", "Person, cat or empty scene", "No food, watch again after 2 s"],
        ["error", "No answer", "No food in the demo; offline rule in the final design"],
    ], widths=["20%", "36%", "44%"]))
    a(section("Monitor Protocol and the Live 3D Page"))
    a("""<p>The STM32 also writes its state on USART3, which the ST-LINK turns into a USB serial port on the computer.
These lines serve two purposes: debugging, and a live 3D model of the dispenser that follows the real motor
(<code>hardware/live_demo</code>). The page reads the port with the Web Serial API and turns the 3D auger by the
exact number of steps reported, so kibble falls in the virtual bowl only when the real motor turns. The page reads
exactly the lines the feeder demo already writes, so no firmware change is needed; it has been tested in its
simulation mode and is still to be tested with the real board.</p>""")
    a(table("Monitor lines on USART3", ["Line", "When", "Used by the 3D page for"], [
        ["D,812", "every 500 ms", "the distance bar and the 40 cm mark"],
        ["PRESENT, PHOTO", "a check starts", "the flow chips"],
        ["AI,biscuit,86,serve", "the camera answered", "the recognition panel"],
        ["FEED,1,serve", "a burst starts", "the motor state"],
        ["P,3240", "every 40 steps, about every 50 ms", "the auger angle (3200 steps = 1 turn)"],
        ["STOP,6400", "a burst ends", "the final position"],
        ["NOFEED,..., INFO,...", "blocks, errors, meal progress", "the log"],
    ], widths=["26%", "32%", "42%"]))
    a(img(f"{K}/hardware/live_demo/live_demo_preview.png", "The live 3D page of the dispenser after ten turns (simulation mode).", width="88%", border=True))
    a(section("AI Server Architecture"))
    a("""<p>The AI server (Python, FastAPI) is organized in layers whose dependencies point down only: a thin API,
a perception layer that only says who is there, engines of deterministic and unit tested code that compute every
number and decision, a language layer that only words text from facts, and a storage layer that validates every
document against shared JSON Schemas. Figure 7.5 shows the pipelines.</p>""")
    a(img(f"{K}/docs/figures/software_architecture.png", "Software architecture of the AI server (by Zaineb Sassi).", width="100%"))
    a(table("Main server endpoints", ["Endpoint", "Caller", "Purpose"], [
        ["POST /recognize", "ESP32-CAM", "Photo in; dog, confidence and action out"],
        ["GET /feeder/config", "ESP32-CAM", "Schedules, calling order, thresholds"],
        ["POST /feeder/meals, /visits, /alerts", "ESP32-CAM", "Store meals and alerts, validated against the schemas"],
        ["POST /plans", "App", "Feeding plan suggestion"],
        ["POST /reports/daily", "App", "Daily meal report (statistics in code, wording by the model)"],
        ["POST /chat, /chat/stream", "App", "Ask Kibbly, grounded in the dog's real data"],
        ["GET /health", "All", "Liveness check"],
    ], widths=["34%", "18%", "48%"]))
    a(section("Owner App"))
    a("""<p>The owner app is a progressive web app deployed automatically to GitHub Pages on every change. It provides
login, dog profiles, the meal schedule and calling order, and the Ask Kibbly chat that calls the AI server. In the
prototype it runs on sample data stored in the browser; connecting it to the real meals is part of the future work.</p>""")

    # ------------------------------------------------------------ Chapter 8
    a(chapter("Detailed Software Design"))
    a("""<p>This chapter documents the main routines of the STM32 firmware. The program is written against the STM32
HAL for start up and GPIO setup, and directly against the registers for the UARTs and the cycle counter, so that the
timing of each line is predictable.</p>""")
    a(section("Start Up and Safe Initial State"))
    a("""<p>The clock runs from the internal 16 MHz HSI oscillator without the PLL, as in the component tests. Before any
pin becomes an output, its level is written first: EN high (motor off), STEP, DIR and TRIG low, LEDs off. A pin can
therefore never glitch the motor on during a reset, which implements requirement NF3. The DWT cycle counter is
enabled to give microsecond time stamps.</p>""")
    a(code("""
/* levels set before the pins become outputs: motor off, STEP, DIR and TRIG low, LEDs off */
HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_SET);      /* EN high: driver disabled */
HAL_GPIO_WritePin(GPIOF, GPIO_PIN_13, GPIO_PIN_RESET);    /* DIR */
HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_RESET);     /* STEP */
HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);    /* TRIG */
...
CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;           /* DWT cycle counter on */
DWT->CYCCNT = 0;
DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
"""))
    a(section("Presence Detection"))
    a("""<p>A measurement sends a 10 µs pulse on TRIG, waits for ECHO to rise (time out 30 ms), then times the high
pulse with the cycle counter (time out 40 ms, readings above 25 ms are discarded). Successive measurements are
spaced by at least 70 ms so that late echoes of the previous one die out. The main loop accepts a presence only when
the distance stays below 250 mm for 300 ms, which filters a hand passing by; a hysteresis (300 mm to call the bowl
clear) avoids flicker at the threshold.</p>""")
    a(code("""
static uint32_t distance_mm(void)
{
  while (HAL_GetTick() - last_sonar_ms < SONAR_PERIOD_MS) { }   /* 70 ms between pings */
  last_sonar_ms = HAL_GetTick();
  if (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_SET) return 0;   /* echo stuck high */
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET);
  delay_us(10);
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);
  uint32_t t = micros();
  while (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_RESET)
    if (micros() - t > 30000U) return 0;                         /* no echo */
  t = micros();
  while (HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_15) == GPIO_PIN_SET)
    if (micros() - t > 40000U) return 0;
  uint32_t echo_us = micros() - t;
  return (echo_us > 25000U) ? 0U : (echo_us * 10U) / 58U;
}
"""))
    a(section("Camera Link"))
    a("""<p>The link is polled: <code>read_line()</code> empties the receive register while RXNE or the overrun flag
ORE is set, and returns a full line when it sees a newline. Reading SR then DR also clears an overrun, so a burst of
bytes can never lock the UART. Before each request old bytes are dropped, so a late answer to a previous photo is
never taken for the new one.</p>""")
    a(code("""
static int ask_camera(const char *meal_dog, char *answer)
{
  while (read_line(USART6, camera_line, &camera_length)) { }   /* drop anything old */
  put(USART6, "PHOTO"); if (meal_dog) { put(USART6, ","); put(USART6, meal_dog); }
  put(USART6, "\\n");
  uint32_t start = HAL_GetTick();
  while (HAL_GetTick() - start < ANSWER_WAIT_MS)               /* 12 s */
    if (read_line(USART6, camera_line, &camera_length) && strncmp(camera_line, "DOG,", 4) == 0) {
      strcpy(answer, camera_line);
      put(USART6, "OK\\n");
      return 1;
    }
  return 0;                                                       /* time out: error */
}
"""))
    a(section("Dispensing"))
    a("""<p>One burst enables the driver, sets the direction, waits 5 µs (the DRV8825 needs 650 ns of setup), and
produces 3200 STEP pulses with a half period of 625 µs timed by the cycle counter. Every 40 steps the position is
written to the monitor for the 3D page. The driver is disabled at the end so the motor does not heat while idle.</p>""")
    a(code("""
static void dispense(uint32_t steps, const char *why)
{
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_RESET);  /* EN low: motor on */
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_13, GPIO_PIN_SET);    /* DIR: toward the outlet */
  delay_us(5);
  for (uint32_t i = 0; i < steps; i++) {
    HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_SET);   delay_us(HALF_PERIOD_US);   /* 625 us */
    HAL_GPIO_WritePin(GPIOE, GPIO_PIN_9, GPIO_PIN_RESET); delay_us(HALF_PERIOD_US);
    if (++motor_position % POSITION_EVERY == 0U) { put(USART3, "P,"); print_number(motor_position); put(USART3, "\\r\\n"); }
  }
  HAL_GPIO_WritePin(GPIOF, GPIO_PIN_15, GPIO_PIN_SET);    /* motor off: free and cool */
}
"""))
    a(section("Visit Logic"))
    a("""<p>The function <code>visit()</code> is the body of the state machine from the first photo until the animal
leaves or its meal is done. Its structure, in pseudocode:</p>""")
    a(code("""
visit():
  loop
    action = ask_camera(meal dog) ? action in the DOG line : error
    if action = serve and a meal is running
        dispense(3200); served += 20 g
        if served >= 60 g: meal_done(); wait_until_clear(); return
        wait 1 s; if not still_present(): return          -- meal goes on at the next visit
        continue                                          -- same dog? ask again
    if action = unknown_portion: dispense(800) once per meal; wait_until_clear(); return
    if action = block (or serve with no meal running): red LED; wait_until_clear(); return
    if action = wait and tries < 3: wait 2 s; continue
    if action = nothing or wait: wait 2 s; return
    error: blink the red LED for 5 s; return             -- never feed without recognition
"""))

    # ------------------------------------------------------------ Chapter 9
    a(chapter("Performance Analysis of the Real-Time Design"))
    a("""<p>This chapter analyses the timing of the design in the way of [1, ch. 17 and 18]: first the timing
parameters, then an event sequence analysis of the time critical scenario (a dog arriving), then the jitter of the
motor pulses, the blocking behavior of the cyclic executive, and finally a rate monotonic analysis of the target task
set.</p>""")
    a(section("Timing Parameters"))
    a(table("Timing constants of the firmware and measured times", ["Parameter", "Value", "Source"], [
        ["CPU clock", "16 MHz (HSI, no PLL)", "SystemClock_Config"],
        ["Step half period, step rate, turn time", "625 µs, 800 Hz, 4.0 s (3200 steps)", "HALF_PERIOD_US"],
        ["Sonar period, presence hold, clear hold", "70 ms, 300 ms, 1.5 s", "SONAR_PERIOD_MS, PRESENT_HOLD_MS"],
        ["Presence and clear distances", "250 mm, 300 mm", "PRESENT_MM, CLEAR_MM"],
        ["Recheck delay between bursts", "1 s", "RECHECK_MS"],
        ["Camera answer time out", "12 s (ESP32: connect 3 s, read 10 s)", "ANSWER_WAIT_MS, main.cpp"],
        ["UART character time at 115200 baud, 8N1", "86.8 µs (10 bits)", "computed"],
        ["Photo, WiFi and AI, measured", "0.6 s (link test); photos 0.2 to 0.3 s and AI 0.3 to 0.9 s (run 3)", "test records"],
        ["AI pipeline on the laptop CPU", "267 ms median (+120 ms with the scene check)", "recognition evaluation"],
    ], widths=["40%", "38%", "22%"], small=True))
    a(section("Event Sequence Analysis: Dog Arrives, Motor Starts"))
    a("""<p>The time critical scenario is the arrival of the meal's dog. Requirement NF1 asks for the first auger step
within 2 s of a confirmed presence. Figure 9.1 and Table 9.2 follow the event sequence from the moment the dog comes
within 25 cm.</p>""")
    a(fig(F.latency(), "Timeline of the event sequence in the typical case (bars to scale)."))
    a(table("Event sequence latency", ["Step", "Typical", "Worst case"], [
        ["Wait for the next sonar sample", "35 ms (half a period)", "70 ms"],
        ["Presence hold filter", "300 ms", "300 ms + 70 ms"],
        ["UART PHOTO,biscuit (14 bytes)", "1.2 ms", "1.2 ms"],
        ["Photo capture, WiFi, AI and decision", "0.6 s", "1.2 s (slowest measured), 12 s time out"],
        ["UART DOG,biscuit,86,serve (21 bytes)", "1.8 ms", "1.8 ms"],
        ["Parse, EN low, DIR, 5 µs setup", "< 0.1 ms", "< 0.1 ms"],
        ["<b>Total to the first STEP edge</b>", "<b>about 0.94 s</b>", "<b>about 1.6 s</b> (no food after 12 s)"],
    ], widths=["46%", "24%", "30%"]))
    a("""<p>NF1 is met with margin. The latency is dominated by the AI round trip (about two thirds of the total); the
embedded part, sensing and UART, is under 40 ms apart from the deliberate 300 ms filter. Making the response faster
would therefore require a faster AI host, not faster firmware. When the camera or the server does not answer, the
time out ends the attempt after 12 s and no food is served, which is the safe outcome.</p>
<p><b>One burst cycle.</b> A full 20 g cycle while the dog stays takes the 4.06 s burst, the 1 s recheck delay, up
to 0.21 s for three sonar samples and about 0.6 s for the next photo: about 5.9 s. A 60 g meal of three bursts takes
about 18 s, which is short enough to show live in a demonstration.</p>""")
    a(section("Step Pulse Jitter"))
    a(fig(F.timing_step(), "Timing of the motor signals during a burst, with the monitor line that stretches one step."))
    a("""<p>The step pulses are made in software. Every 40 steps the loop also writes a position line such as
<code>P,3240\\r\\n</code> (8 bytes) to USART3. Because <code>put()</code> waits for each byte to leave the
transmit register, this takes 8 × 86.8 µs = 694 µs, and it happens during the low half of a step. That step lasts
1.94 ms instead of 1.25 ms (Figure 9.2). Over one turn there are 80 such lines, so the burst takes 4.056 s instead
of 4.000 s, 1.4 % longer. The stepper does not lose steps (a longer pause is always safe for a stepper), but the
speed is not perfectly constant and the motor makes a faint tick every 50 ms.</p>
<p>Two fixes are possible: send the monitor line with DMA so the CPU never waits for the UART, or, better, produce
the STEP pulses with timer TIM1 in PWM mode on PE9, which the pin plan already reserves. The pulses are then exact
to one clock cycle whatever the software does, and the CPU only counts the update interrupts.</p>""")
    a(section("Presence Measurement Timing"))
    a(fig(F.timing_sonar(), "Timing of one HC-SR04 measurement."))
    a("""<p>At 18 cm the echo lasts about 1 ms, so a measurement blocks the loop for roughly 1.5 ms. With nothing in
front of the sensor it can block for up to 30 ms (no echo time out). In the target design the echo is captured by
timer TIM4 in input capture mode on PD15, so the measurement costs only two short interrupts.</p>""")
    a(section("Blocking in the Cyclic Executive"))
    a(table("Longest blocking of the main loop", ["Activity", "Blocking time", "Consequence"], [
        ["One burst", "4.06 s", "Sensor, button and camera are not read during the burst"],
        ["Camera time out", "12 s", "The feeder ignores the bowl while it waits"],
        ["Wait until clear", "up to 8 s", "A new animal is not checked before the bowl is clear"],
        ["Error pause", "5 s", "Red LED blinking, nothing else"],
        ["One sonar measurement", "1.5 ms typical, 30 ms with no echo", "Small delay of the loop"],
    ], widths=["26%", "30%", "44%"]))
    a("""<p>In the demo these blockings are acceptable, because they match what the feeder should do anyway (one dog at a
time). They have two real consequences, which the target design removes: a press of the blue button during a burst
is lost unless it is held, and a dog that swaps with another dog <i>during</i> a burst still receives the rest of that
burst (at most 20 g). Smaller bursts (5 g) and a presence check during the burst reduce the second risk.</p>""")
    a(section("Rate Monotonic Analysis of the Target Task Set"))
    a("""<p>For the target architecture of Figure 7.3, the CPU times below are design estimates from the work each task
does at 16 MHz; they must be measured with the DWT counter once the tasks are written. Periods are the real rates of
the design, and event driven tasks use their minimum interarrival time. Priorities follow the rate monotonic rule:
the shorter the period, the higher the priority [1, sec. 17.1].</p>""")
    a(table("Target task set and utilization (estimates at 16 MHz)", ["Priority", "Task", "Period T", "CPU time C", "U = C / T"], [
        ["1", "Motor Output (TIM1 update interrupt, counts steps)", "1.25 ms", "4 µs", "0.0032"],
        ["2", "Audio and Log Output (I2S and UART DMA half transfer)", "16 ms", "400 µs", "0.0250"],
        ["3", "Button Input (EXTI, 50 ms debounce)", "50 ms", "10 µs", "0.0002"],
        ["4", "Presence Input (TIM4 capture)", "70 ms", "50 µs", "0.0007"],
        ["5", "Feeder Control (state machine step)", "70 ms", "200 µs", "0.0029"],
        ["6", "Scale Input (HX711, 25 clock pulses)", "100 ms", "80 µs", "0.0008"],
        ["7", "Camera Link (parse one line)", "100 ms", "150 µs", "0.0015"],
        ["", "<b>Total utilization</b>", "", "", "<b>0.0343</b>"],
    ], widths=["10%", "47%", "13%", "15%", "15%"], small=True))
    a("""<p>The Liu and Layland bound for n = 7 tasks is n(2<sup>1/n</sup> − 1) = 0.729 [11]. The estimated utilization
of 0.034 is far below it, so the task set is schedulable under rate monotonic priorities even if the estimates were
ten times too low. The processor is not the limit; the design is limited by I/O times (the AI round trip and the
deliberate filters), which is typical of control systems of this kind. Running the core at 180 MHz with the PLL, as
the STM32F439 allows, would add another factor of 11 of margin.</p>""")

    # ------------------------------------------------------------ Chapter 10
    a(chapter("Implementation, Testing and Results"))
    a(section("Test Method"))
    a("""<p>Hardware was brought up in an incremental way: each component was first wired and tested alone with its own
small program and a written record (component, wiring, code, test table, problems and fixes), then the tested parts
were combined. All test programs are in <code>firmware/tests/</code> and all records in
<code>hardware/03_component_tests/</code>.</p>""")
    a(table("Integration steps (status on 17 December 2026)", ["Step", "What", "Status"], [
        ["1", "List of hardware and its real inventory", "Done 24 November"],
        ["2", "System architecture matched to the real parts", "Done"],
        ["3", "Wiring and testing each component alone", "6 of 10 tested: motor, HC-SR04, camera, camera link, load cell, power. Clock and button programs written, not run"],
        ["4", "Wiring list and 11 circuit drawings", "Done"],
        ["5", "Firmware for the STM32 and the ESP32", "Feeder demo and camera link done 17 December"],
        ["6", "Testing two or more components together", "Full chain works; presence feeding partly; fill by weight written, not run"],
        ["7", "Final system", "Assembly with the printed dispenser"],
    ], widths=["8%", "50%", "42%"]))
    a(section("Stepper Motor and Driver"))
    a(table("Motor and driver tests (30 November and 17 December 2026)", ["Test", "Expected", "Measured", "Pass"], [
        ["Turn forward plus pause", "4 s + 1 s", "5.0 s", "yes"],
        ["Turn back", "4 s", "4.0 s", "yes"],
        ["Rest with EN high", "2 s", "2.0 s", "yes"],
        ["First motor", "turns forward, then back", "shook, ground, crept the same way", "no: faulty coil"],
        ["Second motor", "turns forward, then back", "works", "yes"],
        ["Vref", "0.50 V (1 A)", "0.40 V (0.8 A)", "not raised yet"],
        ["Heat after 5 minutes of continuous turning", "warm", "hot, the motor started to lag", "no"],
        ["With the auger, 800 steps/s (17 Dec)", "turns both ways", "works", "yes"],
        ["With the auger, 400 steps/s, 3 turns (17 Dec)", "turns", "buzzed, turned little or not at all", "no"],
    ], widths=["34%", "22%", "28%", "16%"], small=True))
    a("""<p>The signal timings were read from the STM32 pin registers through the ST-LINK while the program ran. The first
motor shook and crept in the same direction whatever DIR asked, while the signals were confirmed correct: this is
the behavior of a stepper with one open coil or mixed coil pairs. A second motor worked, so the first one was set
aside as faulty.</p>
<p>Two later results matter for the design. The motor became hot after five minutes of the test program, which keeps
it energized almost all the time; the feeder program avoids this by disabling the driver between bursts (NF3). And
with the auger fitted, the motor buzzed without turning at 400 steps per second while every pulse was confirmed on
the pins, but turned reliably at 800 steps per second, which is the rate kept in all the programs.</p>""")
    a(section("Ultrasonic Sensor"))
    a(table("HC-SR04 test (30 November 2026, about 200 readings per line)", ["Test", "Expected", "Measured", "Pass"], [
        ["Program runs", "one line every 100 ms", "10 lines/s", "yes"],
        ["Wall in front", "steady reading", "90 to 91 cm, within 1 cm", "yes"],
        ["Hand at 50 cm", "clear", "48 to 55 cm, clear", "yes"],
        ["Hand at 42 to 44 cm", "clear (above 40 cm)", "42 to 44 cm", "yes"],
        ["Hand at 30 to 36 cm", "present", "30 to 36 cm, present", "yes"],
        ["Hand at 12 to 18 cm", "present", "12 to 18 cm, present", "yes"],
        ["Failed readings", "rare", "1 of 200", "yes"],
    ], widths=["30%", "24%", "30%", "16%"]))
    a("""<p>In the feeder demo the sensor revealed a placement problem rather than a sensor fault: an object on the table
at 22.5 cm sat inside the 25 cm trigger, so the feeder took photos all the time, and the phone showing the dog was
often beside the sensor beam (38 to 51 cm) while the camera saw it. The rule kept from this is that nothing but the
dog may be within 30 cm of the sensor, and the sensor and the camera must point at the same spot.</p>""")
    a(section("Camera and Recognition"))
    a("""<p>The recognition model was evaluated in two ways. First, offline on the public DogFaceNet dataset [6]:
8,363 face images of 1,393 dogs, split into training, calibration and test dogs with no overlap, in 1,500 simulated
homes of 2 to 4 dogs, with photos degraded to simulate the feeder camera. Second, live, with the real ESP32-CAM
looking at dog photos on a phone screen.</p>""")
    a(fig(F.recog_chart(), "Offline recognition on held-out dogs at feeder camera quality, 3 enrollment photos, 2 photos per check.", width="88%"))
    a("""<p>DINOv2 [7] is far better than CLIP [8] at telling two dogs apart. A small learned layer (one 384 × 384
matrix trained in 20 seconds) raises the right dog rate from 82.2 % to 91.3 % and meets the 90 % target, while the
wrong dog rate stays at 0.0 %. Strangers are accepted 2.1 % of the time, just above the 2 % target. YOLO alone missed
close up faces, which was fixed by a CLIP scene check when YOLO finds no dog.</p>""")
    a(fig(F.live_chart(), "Live tests with the ESP32-CAM: share of correct decisions per group, 4 checks each.", width="88%"))
    a("""<p>All wrong checks of runs 1 and 2 happened while the phone was being swapped (the camera still saw the
previous dog or nothing), not with a dog clearly in front of the camera. Run 3, with both dogs enrolled straight from
the ESP32-CAM, gave 12 of 12. These 36 checks show that the chain works; they are not yet an accuracy figure for real
dogs, which move and are lit differently.</p>""")
    a(img(f"{K}/ai_v2/evaluation/real_camera/2026-11-16_run2/check_0001_1.jpg", "Biscuit as seen by the ESP32-CAM (640 × 480, photo shown on a phone).", width="48%"))
    a(section("Load Cell and HX711"))
    a(table("Load cell test and calibration (17 December 2026)", ["Test", "Expected", "Measured", "Pass"], [
        ["Readings arrive", "about 10 per second", "10 per second", "yes"],
        ["Empty scale, raw value", "steady, mid range", "503 000 to 515 000, steady", "yes"],
        ["Noise, empty", "small", "±50 counts (±0.2 g)", "yes"],
        ["300 g object, calibration 1", "steady change", "+114 200 (381 counts/g)", "yes"],
        ["Same object read back", "300 g", "299.3 to 299.6 g, back to 0.0 g", "yes"],
        ["280 g object, calibration 2", "steady change", "+103 150 (368 counts/g)", "yes"],
        ["Two calibrations agree", "same value", "381 and 368: 3.5 % apart", "to check"],
        ["Drift over minutes, empty", "under 1 g", "0 to −0.3 g, up to −1 g after a long run", "yes"],
    ], widths=["32%", "20%", "34%", "14%"], small=True))
    a("""<p>The scale resolves well under one gram, which is enough for 5 g bursts. Two problems were found on the way:
without its 3.3 V supply the HX711 produced about 425 fake readings per second (the data pin simply followed the
clock through the unpowered chip), and a reading stuck at the bottom limit came from a wrong voltage on A−. The 3.5 %
gap between the two calibrations is still open: one of the two objects is probably not the weight assumed, so both
will be weighed on a kitchen scale. The value 368 counts per gram is used for now.</p>""")
    a(section("Power Supply"))
    a("""<p>The XL4015 was set to 5.0 V with its screw and measured at 5.0 V, and the whole circuit ran from the 12 V
adapter. Removing the Nucleo 5V wire when the converter was installed had a side effect found during the camera link
test: with the USB cable alone, the camera rail has no power (0.1 V measured), because the converter only runs from
the adapter. The power up order is therefore USB first, then the adapter. The load test (5 V rail while the motor
turns and the camera uses WiFi) is not measured yet.</p>""")
    a(section("ESP32-CAM Link to the STM32"))
    a(table("Camera link test with the AI server (17 December 2026)", ["Test", "Expected", "Measured", "Pass"], [
        ["Link at start", "OK, link OK", "OK, link OK", "yes"],
        ["STATUS", "IP, server, signal", "ip 172.20.10.7, server 172.20.10.6:8000, signal −41 dBm, camera ok", "yes"],
        ["First run, 7 presses with Biscuit", "serve and one turn", "6 × serve (66 to 80 %) with a full turn; 1 × none", "yes"],
        ["Second run, 15 presses", "right answer each time", "Biscuit 7 × serve (67 to 90 %), Mochi 3 × block (66 to 81 %), empty 6 × nothing; every turn completed", "yes"],
    ], widths=["26%", "20%", "40%", "14%"], small=True))
    a("""<p>Every press was answered. About one time in fifteen the camera's OK arrived as an empty line; the DOG line
that follows always arrived, so feeding is not affected, and the polled line reader of Section 8.3 simply skips the
empty line. Biscuit was served at confidences as low as 66 %, below the 80 % written in the first architecture
document. The serve decision is made by the AI server (Figure 6.6), not by the STM32, and the team is aligning the
threshold in the server with the architecture document; the question is open with the AI lead.</p>""")
    a(section("Autonomous Feeder Chain"))
    a("""<p>On 17 December 2026 the STM32, the ESP32-CAM, the AI server and the motor worked together for the first time.
With the camera link test, the camera answered <code>DOG,biscuit,86,serve</code> 0.6 s after the PHOTO request, and
the motor turned one turn. The same day the autonomous feeder demo, triggered by the ultrasonic sensor instead of a
button, was tested end to end. For a portion that is easy to see, the test laptop used three turns per serve and one
serve per meal, with Mochi's meal first; the repository version keeps one turn per burst and Biscuit first.</p>""")
    a(table("Autonomous chain test (17 December 2026)", ["Step", "Expected", "Measured", "Pass"], [
        ["Start", "camera link OK, Mochi's meal", "camera link OK, now serving the meal of mochi", "yes"],
        ["Mochi shown", "serve", "DOG,mochi,81,serve, 9600 steps", "yes"],
        ["Biscuit shown", "serve", "DOG,biscuit,91,serve, 9600 steps", "yes"],
        ["Biscuit or Mochi again", "block (no seconds)", "block: every dog has eaten", "yes"],
        ["Dog the AI does not know", "small portion once per meal", "DOG,unknown,40,unknown_portion: quarter turn once, then refused", "yes"],
        ["Nothing in front", "nothing", "DOG,none,0,nothing", "yes"],
        ["New day", "Mochi's meal again", "new day, Mochi recognized and served", "yes"],
        ["Repository settings (Biscuit first)", "Mochi blocked, Biscuit served", "Mochi block at 79 % and 90 %, Biscuit serve at 78 % with one turn", "yes"],
    ], widths=["24%", "22%", "40%", "14%"], small=True))
    a("""<p>The weak point is not the software but the aiming of the two sensors: in one run 31 of 38 visits gave
<code>DOG,none</code>, because the ultrasonic sensor saw the phone while the camera did not. With the sensor and the
camera side by side, pointing the same way, and the dog photo about 15 cm in front of both, the chain behaves as
designed. Still to test: the repository settings end to end, the live 3D page with the real board, and the chain
powered from a USB charger without a laptop.</p>""")
    a(table("Demo script and expected result", ["#", "Action", "Expected result"], [
        ["1", "Start the AI server, power the Nucleo", "camera link OK within 25 s"],
        ["2", "Show Mochi during Biscuit's meal", "red LED, no food"],
        ["3", "Show Biscuit", "motor turns, again while Biscuit stays, until 60 g"],
        ["4", "Show Mochi", "Mochi's meal is served"],
        ["5", "Show Biscuit again", "blocked: no seconds"],
        ["6", "Press the blue button once", "new day"],
    ], widths=["6%", "46%", "48%"]))
    a(section("Generative AI Features"))
    a("""<p>The feeding plan generator and the daily meal report compute every number in tested code and only use the
language model (gemma3:4b, run locally with Ollama) to word the result, with output guards that reject text whose
numbers do not match the facts or that contains medical claims. The Ask Kibbly chat passed 24 of 25 evaluation cases
on 30 November 2026.</p>""")

    # ------------------------------------------------------------ Chapter 11
    a(chapter("Discussion"))
    a(section("Technical Challenges and How We Overcame Them"))
    a(table("Main challenges", ["Challenge", "Cause", "Solution"], [
        ["Motor shook and crept the same way in both directions", "Faulty coil in the first motor", "Checked the signals on the pins through the ST-LINK, swapped in a second motor"],
        ["HC-SR04 gave no echo, a stuck echo, then a fixed 4 cm", "Wiring errors and the sensor hearing itself", "Rewired step by step; echo through a 1 kΩ / 2 kΩ divider; 5 V supply"],
        ["5 V echo on a 3.3 V input", "HC-SR04 is a 5 V part", "Voltage divider; found that swapping the resistors gives only 1.7 V"],
        ["ESP32-CAM restarted on WiFi", "Current peaks on the 5 V rail", "470 µF capacitor next to the module, separate supply wires"],
        ["ESP32-CAM has no USB port", "No programmer board", "Flashed it through the ESP32 DevKit V1 with its chip held in reset"],
        ["Campus WiFi blocks device to device traffic", "Client isolation", "Phone hotspot on 2.4 GHz; the server tells the camera its address"],
        ["No real dogs for the dataset", "Team has no dogs at hand", "Public dataset, camera simulation, enrollment from the ESP32-CAM itself"],
        ["3D print of the tube failed", "Printed on a 50 mm base with large overhangs", "Overhang analysis, print on the feet with tree supports"],
        ["Torque margin", "Vref set to 0.8 A", "Torque calculation; raise Vref to 0.50 to 0.60 V"],
        ["HX711 gave about 425 readings per second, all −1", "HX711 not powered: data pin followed the clock", "Wired VCC and GND, then a meter self test of the board"],
        ["Two scale calibrations 3.5 % apart", "Reference objects not the assumed weight, or the mount moved", "Step by step calibration on spoken cues; objects to weigh on a kitchen scale"],
        ["Motor buzzed without turning at 400 steps/s with the auger", "Resonance or too little current (Vref 0.40 V)", "Kept 800 steps/s, which turns reliably; Vref to raise"],
        ["Camera dead after the power change (0.1 V)", "5 V rail now fed only by the XL4015 from the adapter", "Power up order: USB, then adapter; trace the 5 V chain"],
        ["Many DOG,none answers in the chain test", "Sensor and camera aimed at different spots", "Sensor beside the camera, same direction, dog photo at 15 cm"],
        ["Printed parts might miss the deadline", "Long print times", "Live 3D page that follows the real motor as a backup demonstration"],
    ], widths=["28%", "30%", "42%"], small=True))
    a(section("Quality Attributes"))
    a(table("Quality attributes of the design [1, ch. 16]", ["Attribute", "How Kibbly addresses it"], [
        ["Safety", "Motor disabled outside bursts and during reset; no food without recognition in the demo; overload stop on the scale"],
        ["Performance", "Response about 1 s; CPU utilization estimated at 3 % for the target task set"],
        ["Availability", "STM32 keeps the meal logic locally; offline feeding and SD card logs designed"],
        ["Maintainability", "Every tuning value is a named constant; one object per device; text protocol readable by people"],
        ["Testability", "One test program and record per component; AI rules in unit tested code; serial monitor of every step"],
        ["Security", "Feeder endpoints require the X-Kibbly-Key header; owner endpoints behind the login"],
        ["Scalability", "Up to four dogs per feeder and four meals per dog; server ready to move to the cloud"],
        ["Traceability", "Requirements (Chapter 3) traced to use cases, states, tests and status"],
    ], widths=["22%", "78%"]))
    a(section("Limitations"))
    a("""<ol>
<li>Recognition was tested on photos shown on a phone, not on live dogs.</li>
<li>The scale works and is calibrated, but it is not yet used by the feeder program: grams are still counted from
motor turns and the jam check is not active. Sound, SD card and tank sensor have no driver yet, and the clock and
button programs have not been run on the board.</li>
<li>The motor current is still 0.8 A (Vref 0.40 V): the motor runs hot when energized for minutes and buzzed at 400
steps per second with the auger.</li>
<li>The ultrasonic sensor and the camera must be aimed at the same spot; otherwise visits end with no dog seen.</li>
<li>The demo refuses food when the camera does not answer; the offline feeding rule is designed but not coded.</li>
<li>The cyclic executive blocks during long actions (Section 9.5).</li>
<li>The grams per turn are assumed (20 g) until calibrated with the scale.</li>
</ol>""")

    a(chapter("Conclusion and Future Work"))
    a(section("Conclusion"))
    a("""<p>Kibbly shows that a low cost embedded system can solve a real problem of multi-dog homes: knowing which dog
eats and giving each dog its own portion. Following COMET/RTE and SysML, we modeled the requirements, the structure
and the behavior of the feeder, designed a hardware architecture around an STM32F439ZI and an ESP32-CAM, a 3D printed
auger dispenser, and an AI server that recognizes dogs with 91.3 % right and 0.0 % wrong decisions on held-out dogs.
The timing analysis shows that the feeder answers a dog in about one second and that the target task set uses about
3 % of the processor. On 17 December 2026 the complete chain ran on the real hardware: the ultrasonic sensor saw the
dog, the camera recognized it, and the motor served it, with serve, block, no seconds, unknown dog and new day all
behaving as designed. Six of the ten components have passed their individual tests, including a load cell
calibrated to well under one gram.</p>""")
    a(section("Future Work"))
    a(table("Next steps", ["#", "Work", "Why"], [
        ["1", "Raise Vref to 0.50 to 0.60 V, then repeat the heat test", "Torque margin for the auger; no buzz"],
        ["2", "Run the fill by weight test; calibrate grams per turn; jam check in the feeder", "Weigh instead of count; detect a jam or an empty tank"],
        ["3", "Run the clock and button test programs already written", "Meal times and the local button"],
        ["4", "STEP pulses from TIM1 PWM, echo with TIM4 input capture", "Remove the jitter and the busy waits (Chapter 9)"],
        ["5", "FreeRTOS with the seven tasks of Figure 7.3", "No blocking; button and camera always served"],
        ["6", "MAX98357A calls, microSD clips and logs, schedule from the app", "The dog's call, offline operation"],
        ["7", "Offline rule: serve in the owner's order without recognition", "Availability when WiFi is down"],
        ["8", "Meal reports from the feeder to the app through the server", "The owner sees who ate what"],
        ["9", "Tests with real dogs; cloud AI host; live 3D page on the board", "Real accuracy; faster answers"],
        ["10", "Custom PCB and enclosure", "From breadboard to product"],
    ], widths=["6%", "50%", "44%"]))
    return "".join(h)


def references():
    refs = [
        "H. Gomaa, <i>Real-Time Software Design for Embedded Systems</i>. Cambridge University Press, 2016.",
        "S. Friedenthal, A. Moore and R. Steiner, <i>A Practical Guide to SysML: The Systems Modeling Language</i>, 3rd ed. Morgan Kaufmann, 2014.",
        "STMicroelectronics, <i>UM1974: STM32 Nucleo-144 boards user manual</i>.",
        "STMicroelectronics, <i>RM0090: Reference manual, STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439</i>.",
        "Texas Instruments, <i>DRV8825 Stepper Motor Controller IC</i>, datasheet.",
        "G. Mougeot, D. Li and S. Jia, \"A deep learning approach for dog face verification and recognition,\" PRICAI 2019 (DogFaceNet dataset).",
        "M. Oquab et al., \"DINOv2: Learning Robust Visual Features without Supervision,\" 2023.",
        "A. Radford et al., \"Learning Transferable Visual Models From Natural Language Supervision (CLIP),\" ICML 2021.",
        "Ultralytics, <i>YOLO11</i> documentation, 2024.",
        "Espressif Systems, <i>ESP32 Technical Reference Manual</i> and esp32-camera driver.",
        "C. L. Liu and J. W. Layland, \"Scheduling Algorithms for Multiprogramming in a Hard-Real-Time Environment,\" <i>Journal of the ACM</i>, 20(1), 1973.",
        "Association for Pet Obesity Prevention, <i>2022 Pet Obesity Prevalence Survey</i>.",
        "Real Time Engineers Ltd., <i>FreeRTOS Reference Manual</i>.",
        "Kibbly project repository (firmware, hardware, AI server, app), github.com/sourcandy101/kibbly, December 2026.",
    ]
    out = unnumbered("References", "refs") + '<ol class="refs">' + "".join(f"<li>{r}</li>" for r in refs) + "</ol>"
    return out


def appendices():
    from doc import TABS
    h = []
    a = h.append
    a(unnumbered("Appendix A. Pin Plan of the NUCLEO-F439ZI", "appA"))
    rows = [
        ["DRV8825", "STEP", "PE9", "D6, CN10 pin 4", "TIM1 CH1"], ["DRV8825", "DIR", "PF13", "D7, CN10 pin 2", "GPIO out"],
        ["DRV8825", "EN (low = on)", "PF15", "D2, CN10 pin 12", "GPIO out, 10 kΩ to 3.3 V"],
        ["HX711", "DOUT", "PF14", "D4, CN10 pin 8", "GPIO in"], ["HX711", "SCK", "PE13", "D3, CN10 pin 10", "GPIO out"],
        ["HC-SR04", "TRIG", "PD14", "D10, CN7 pin 16", "GPIO out"], ["HC-SR04", "ECHO via divider", "PD15", "D9, CN7 pin 18", "TIM4 CH4 capture"],
        ["VL53L0X, DS3231", "SCL", "PB8", "D15, CN7 pin 2", "I2C1"], ["VL53L0X, DS3231", "SDA", "PB9", "D14, CN7 pin 4", "I2C1"],
        ["microSD", "SCK", "PA5", "D13, CN7 pin 10", "SPI1"], ["microSD", "MISO", "PA6", "D12, CN7 pin 12", "SPI1"],
        ["microSD", "MOSI", "PB5", "D22, CN7 pin 13", "SPI1"], ["microSD", "CS", "PE11", "D5, CN10 pin 6", "GPIO out"],
        ["MAX98357A", "BCLK", "PC10", "D45, CN8 pin 6", "I2S3 CK"], ["MAX98357A", "DIN", "PC12", "D47, CN8 pin 10", "I2S3 SD"],
        ["MAX98357A", "LRC", "PA4", "D24, CN7 pin 17", "I2S3 WS"],
        ["ESP32-CAM", "STM32 TX → IO14 (1 kΩ)", "PC6", "D16, CN7 pin 1", "USART6 TX"], ["ESP32-CAM", "STM32 RX ← IO15", "PC7", "D21, CN7 pin 11", "USART6 RX"],
        ["Button", "input", "PF12", "D8, CN7 pin 20", "EXTI, pull-up"], ["Status LED", "output", "PG14", "D1, CN10 pin 14", "GPIO, 330 Ω"],
        ["ST-LINK monitor", "TX, RX", "PD8, PD9", "on board", "USART3"], ["On board", "LD1, LD2, LD3, B1", "PB0, PB7, PB14, PC13", "on board", "GPIO"],
    ]
    a(table("Pin plan (avoids the pins used by Ethernet, USB and the ST-LINK)", ["Part", "Signal", "Pin", "Header", "Peripheral"], rows,
            widths=["18%", "24%", "16%", "20%", "22%"], small=True))
    a(unnumbered("Appendix B. UART Message Reference", "appB"))
    a(table("Complete board to board protocol (demo lines and final design)", ["Direction", "Message", "Meaning"], [
        ["STM32 → ESP32", "PING", "Camera present? (answer OK)"], ["STM32 → ESP32", "PHOTO[,dog]", "Photo and recognition"],
        ["STM32 → ESP32", "STATUS", "IP address, server, WiFi signal, camera state"],
        ["ESP32 → STM32", "DOG,who,percent,action", "Recognition answer"],
        ["STM32 → ESP32", "MEAL,dog,time,served,eaten,recognized,conf", "Meal log (final design)"],
        ["STM32 → ESP32", "ALERT,type", "jam, low_tank, empty_tank, unknown_dog, wrong_dog, skipped, power_cut"],
        ["STM32 → ESP32", "TANK,percent", "Tank level"], ["ESP32 → STM32", "SCHED,dog,order,time,grams,...", "Schedule of one dog"],
        ["ESP32 → STM32", "CLIP,dog,bytes", "A voice clip follows, for the SD card"], ["ESP32 → STM32", "TIME,epoch", "Internet time for the clock"],
        ["ESP32 → STM32", "WIFI,0|1|2", "Offline, connected, pairing"], ["STM32 → ESP32", "PAIR", "Start WiFi pairing"],
        ["Both", "OK, ERR", "Reply to every message"],
    ], widths=["18%", "40%", "42%"], small=True))
    a(unnumbered("Appendix C. Repository Map", "appC"))
    a(table("Where each part of the project lives", ["Folder", "Content"], [
        ["firmware/stm32_feeder_demo", "Autonomous feeder demo (STM32, C)"], ["firmware/esp32_feeder_link", "ESP32-CAM link: PHOTO in, DOG out (PlatformIO)"],
        ["firmware/tests", "Component test programs: stepper, HC-SR04, camera link"],
        ["hardware/01 to 04", "Hardware list, system architecture, component tests, wiring list"],
        ["hardware/circuits_by_part", "11 breadboard circuits, one per part, and the full circuit"],
        ["hardware/3d_models", "Auger, dispenser tube and scale (Blender scripts and STL files)"],
        ["hardware/live_demo", "Live 3D page that follows the real motor"],
        ["ai_v2", "AI server: perception, engines, language, storage, evaluations"],
        ["app", "Owner web app (PWA)"], ["schemas", "JSON Schemas of the data model"], ["docs", "Specification, protocols, figures"],
    ], widths=["32%", "68%"]))
    return "".join(h)
