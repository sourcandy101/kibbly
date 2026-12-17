"""Every diagram of the Kibbly report, drawn from the facts in the repository."""
from svg import D, INK, GREY, ACC, ACC_L, LIGHT, hbar, vbar


# 1. System overview -------------------------------------------------------
def overview():
    d = D(780, 420)
    # cloud layer
    d.rect(10, 10, 760, 110, fill="#fafafa", stroke=GREY, dash="5 4")
    d.text(22, 28, "Cloud and software layer", size=11, anchor="start", weight="bold", fill=GREY)
    d.block(40, 42, 190, 62, "Owner web app (PWA)", "software", fill="#fff")
    d.block(295, 42, 190, 62, "AI server (Python)", "software")
    d.block(550, 42, 190, 62, "Firebase database", "data store")
    d.line([(230, 73), (295, 73)], end="open", start="open", label="HTTP", ldy=-6)
    d.line([(485, 73), (550, 73)], end="open", start="open", label="Admin SDK", ldy=-6)
    # feeder layer
    d.rect(10, 140, 760, 120, fill="#fafafa", stroke=GREY, dash="5 4")
    d.text(22, 158, "Feeder: embedded controllers", size=11, anchor="start", weight="bold", fill=GREY)
    d.block(150, 172, 210, 70, "ESP32-CAM", "embedded processor", comps=None)
    d.text(255, 232, "camera and WiFi link", size=10, fill=GREY)
    d.block(450, 172, 230, 70, "NUCLEO-F439ZI", "embedded processor")
    d.text(565, 232, "real-time control (STM32F439ZI)", size=10, fill=GREY)
    d.line([(360, 207), (450, 207)], end="open", start="open", label="UART 115200", ldy=-6)
    d.line([(390, 104), (255, 172)], end="open", start="open", label="WiFi, HTTP\n(photo, decision)", ldx=-48, ldy=-2)
    # parts
    d.rect(10, 280, 760, 130, fill="#fafafa", stroke=GREY, dash="5 4")
    d.text(22, 298, "Sensors and actuators", size=11, anchor="start", weight="bold", fill=GREY)
    parts = [("Stepper +\nDRV8825", "actuator"), ("Load cell\nHX711", "sensor"),
             ("Presence\nHC-SR04", "sensor"), ("Tank level\nVL53L0X", "sensor"), ("Clock\nDS3231", "timer"),
             ("Speaker\nMAX98357A", "actuator"), ("microSD\ncard", "storage"), ("Button\nand LED", "user I/O")]
    x = 22
    for name, st in parts:
        d.block(x, 312, 86, 62, name, st, namesize=10.2)
        d.line([(x + 43, 312), (565, 242)], end=None, stroke="#9a9a9a", sw=0.8)
        x += 93
    d.text(390, 400, "Tested: motor, HC-SR04, ESP32-CAM and its link, load cell, power. Wired and documented: all parts.", size=10.5, fill=GREY)
    return d.svg()


# 2. Requirements diagram ---------------------------------------------------
def requirements():
    d = D(780, 430)
    d.frame(5, 5, 770, 420, "req [Package] Kibbly Requirements")
    def req(x, y, w, rid, name, txt):
        d.rect(x, y, w, 82, fill="#fff")
        d.text(x + w / 2, y + 15, "«requirement»", size=10, fill=GREY)
        d.text(x + w / 2, y + 30, name, size=11.5, weight="bold")
        d.add(f'<line x1="{x}" y1="{y + 37}" x2="{x + w}" y2="{y + 37}" stroke="{INK}"/>')
        d.text(x + 6, y + 51, f"id = {rid}", size=9.8, anchor="start")
        d.text(x + 6, y + 64, txt, size=9.8, anchor="start")
    req(290, 36, 210, "R0", "Feed Every Dog Right", "text = Each dog gets its own\nportion, never another's")
    req(20, 170, 175, "R1", "Recognize Dog", "text = Identify the dog at\nthe bowl from a photo")
    req(210, 170, 175, "R2", "Serve Portion", "text = Dispense the meal\nin bursts while it stays")
    req(400, 170, 175, "R3", "Block Wrong Dog", "text = No food for a dog\nwhose meal it is not")
    req(590, 170, 175, "R4", "Detect Presence", "text = Start a check when\nan animal is at the bowl")
    for cx in (107, 297, 487, 677):
        d.line([(cx, 170), (cx, 150), (395, 150), (395, 118)], end=None)
    d.add(f'<circle cx="395" cy="124" r="6" fill="#fff" stroke="{INK}"/><line x1="389" y1="124" x2="401" y2="124" stroke="{INK}"/><line x1="395" y1="118" x2="395" y2="130" stroke="{INK}"/>')
    req(20, 318, 230, "NF2", "Recognition Accuracy", "text = Right dog at least 90 %,\nwrong dog at most 2 %")
    req(275, 318, 230, "NF1", "Response Time", "text = First auger step under 2 s\nafter a confirmed presence")
    req(530, 318, 230, "NF3", "Safe Motor State", "text = Driver disabled whenever\nthe auger is not dispensing")
    d.line([(107, 318), (107, 252)], end="open", dash="5 3", label="«deriveReqt»", ldx=44, ldy=4)
    d.line([(297, 318), (297, 252)], end="open", dash="5 3", label="«deriveReqt»", ldx=-44, ldy=4)
    d.line([(645, 318), (645, 290), (345, 290), (345, 252)], end="open", dash="5 3", label="«deriveReqt»", ldy=-4, lpos=0.7)
    return d.svg()


# 3. Use case diagram -------------------------------------------------------
def usecases():
    d = D(780, 520)
    d.frame(5, 5, 770, 510, "uc [Package] Kibbly Use Cases")
    d.rect(170, 32, 440, 472, fill="none")
    d.text(390, 50, "Kibbly Smart Feeder", size=12, weight="bold")
    d.actor(70, 110, "Dog")
    d.actor(70, 330, "Owner")
    d.actor(710, 90, "Meal Clock")
    d.text(710, 165, "«actor»", size=9.5, fill=GREY)
    d.actor(710, 250, "AI Server")
    d.text(710, 325, "«external system»", size=9.5, fill=GREY)
    d.actor(710, 390, "Firebase")
    d.text(710, 465, "«external system»", size=9.5, fill=GREY)
    uc = {
        "serve": (300, 118, "Serve Meal"),
        "recog": (480, 90, "Recognize\nDog"),
        "disp": (480, 168, "Dispense\nPortion"),
        "block": (300, 210, "Block Wrong\nDog"),
        "unk": (300, 275, "Feed Unknown\nDog"),
        "off": (480, 250, "Feed Offline\n(planned)"),
        "day": (300, 345, "Start New Day"),
        "prof": (300, 410, "Set Up Dog\nProfile"),
        "plan": (480, 380, "Generate\nFeeding Plan"),
        "rep": (480, 465, "View Reports,\nAsk Kibbly"),
        "mon": (300, 470, "Monitor Feeder\nLive"),
    }
    for k, (x, y, n) in uc.items():
        d.usecase(x, y, 72, 25, n, dash="5 3" if k == "off" else None)
    # actor links
    d.line([(88, 140), (228, 118)], end=None)
    d.line([(88, 150), (228, 210)], end=None)
    d.line([(88, 155), (230, 275)], end=None)
    d.line([(88, 360), (228, 345)], end=None)
    d.line([(88, 365), (228, 410)], end=None)
    d.line([(88, 370), (408, 380)], end=None)
    d.line([(88, 375), (410, 470)], end=None)
    d.line([(88, 380), (228, 470)], end=None)
    d.line([(692, 120), (372, 118)], end=None)
    d.line([(692, 280), (552, 90)], end=None)
    d.line([(692, 285), (552, 380)], end=None)
    d.line([(692, 420), (552, 465)], end=None)
    # include / extend
    d.line([(370, 108), (414, 96)], end="open", dash="5 3", label="«include»", ldy=-4, lsize=9.5)
    d.line([(368, 128), (412, 160)], end="open", dash="5 3", label="«include»", ldy=14, lsize=9.5)
    d.line([(300, 185), (300, 143)], end="open", dash="5 3", label="«extend»", ldx=28, lsize=9.5)
    d.line([(262, 252), (262, 140)], end="open", dash="5 3", label="«extend»", ldx=-28, lpos=0.7, lsize=9.5)
    d.line([(420, 236), (352, 135)], end="open", dash="5 3", label="«extend»", ldx=24, lpos=0.4, lsize=9.5)
    return d.svg()


# 4. Conceptual structural model (bdd) --------------------------------------
def bdd_domain():
    d = D(780, 380)
    d.frame(5, 5, 770, 370, "bdd [Package] Kibbly Problem Domain")
    d.block(275, 34, 230, 52, "Kibbly Feeder", "embedded system")
    items = [
        (16, "HC-SR04\nPresence Sensor", "input device"), (112, "OV2640\nCamera", "input device"),
        (208, "Load Cell +\nHX711", "input device"), (304, "VL53L0X\nTank Sensor", "input device"),
        (400, "Push\nButton", "input device"), (496, "Stepper Motor\n+ Auger", "output device"),
        (592, "Speaker +\nMAX98357A", "output device"), (688, "Status\nLEDs", "output device"),
    ]
    for x, n, st in items:
        d.block(x, 150, 86, 64, n, st, namesize=10)
        d.line([(x + 43, 150), (x + 43, 128), (390, 128), (390, 86)], end=None, start=None)
    d.add(f'<path d="M390,86 l-6,10 l6,10 l6,-10 z" fill="{INK}"/>')
    d.block(150, 262, 150, 58, "DS3231\nReal-Time Clock", "timer", namesize=10.5)
    d.block(330, 262, 150, 58, "microSD Card", "storage", namesize=10.5)
    d.block(510, 262, 160, 58, "Hopper, Tube,\nBowl, Scale Plate", "mechanical", namesize=10.5)
    for cx in (225, 405, 590):
        d.line([(cx, 262), (cx, 240), (395, 240), (395, 128)], end=None, stroke="#888", sw=0.9)
    d.text(390, 352, "Black diamond: composition. Every part belongs to exactly one feeder.", size=10, fill=GREY)
    return d.svg()


# 5. System context ---------------------------------------------------------
def context():
    d = D(780, 260)
    d.frame(5, 5, 770, 250, "bdd [Package] Kibbly System Context")
    d.block(270, 80, 240, 100, "Kibbly Feeder", "embedded system\nblock",
            comps=[("", ["hardware and software"])])
    d.actor(70, 70, "Dog")
    d.actor(70, 150, "Owner", s=0.85)
    d.block(600, 40, 160, 56, "AI Server", "external system")
    d.block(600, 112, 160, 56, "Firebase", "external system")
    d.block(600, 184, 160, 56, "Wall Power 12 V", "external entity")
    d.line([(90, 100), (270, 112)], end=None)
    d.line([(90, 180), (270, 160)], end=None)
    d.line([(510, 100), (600, 68)], end=None)
    d.line([(510, 130), (600, 140)], end=None)
    d.line([(510, 165), (600, 212)], end=None)
    for x, y, t in [(100, 94, "1..4"), (255, 104, "1"), (100, 194, "1..*"), (255, 175, "1"), (520, 92, "1"), (585, 62, "1"),
                    (520, 124, "1"), (585, 134, "1"), (520, 184, "1"), (585, 220, "1")]:
        d.text(x, y, t, size=10)
    return d.svg()


# 6. Software system context -------------------------------------------------
def sw_context():
    d = D(780, 400)
    d.frame(5, 5, 770, 390, "bdd [Package] STM32 Software System Context")
    d.block(285, 150, 210, 92, "Feeder Control\nSoftware", "software system", comps=[("", ["runs on the STM32F439ZI"])])
    ins = [(30, 40, "HC-SR04", "external input device"), (30, 120, "Blue Button B1", "external input device"),
           (30, 200, "Load Cell + HX711", "external input device"), (30, 280, "DS3231 Clock", "external timer")]
    outs = [(590, 30, "DRV8825 + Motor", "external output device"), (590, 105, "Status LEDs", "external output device"),
            (590, 180, "MAX98357A Speaker", "external output device"), (590, 255, "Monitor (USART3)", "external output device")]
    for x, y, n, st in ins:
        dashed = "5 3" if n == "DS3231 Clock" else None
        d.block(x, y, 170, 52, n, st, namesize=11, dash=dashed)
        d.line([(200, y + 26), (285, 196)], end="open" if True else None)
    for x, y, n, st in outs:
        dashed = "5 3" if n == "MAX98357A Speaker" else None
        d.block(x, y, 170, 52, n, st, namesize=11, dash=dashed)
        d.line([(495, 196), (590, y + 26)], end="open")
    d.block(300, 300, 180, 56, "ESP32-CAM\n(proxy for the AI)", "external system", namesize=11)
    d.line([(390, 300), (390, 242)], end="open", start="open", label="USART6", ldx=26)
    d.text(390, 380, "Dashed: not yet run on the board (speaker: no driver yet; clock: test program written).", size=10, fill=GREY)
    return d.svg()


# 7. Internal block diagram of the hardware ---------------------------------
def ibd():
    d = D(800, 560)
    d.frame(5, 5, 790, 550, "ibd [Block] Kibbly Feeder Hardware")
    # STM32 in the middle
    sx, sy, sw, sh = 300, 140, 200, 300
    d.block(sx, sy, sw, sh, "stm : NUCLEO-F439ZI", "part", comps=[("", ["STM32F439ZI Cortex-M4", "3.3 V logic, 16 MHz HSI",
                                                                          "(up to 180 MHz)", "", "TIM1  STEP pulses",
                                                                          "TIM4  ECHO capture", "USART6  camera link",
                                                                          "USART3  ST-LINK monitor", "I2C1  clock, tank",
                                                                          "SPI1  microSD", "I2S3  audio", "DWT  cycle counter"])],
            fill=ACC_L)
    left = [(40, "drv : DRV8825", "STEP PE9, DIR PF13,\nEN PF15", 170), (40, "hx : HX711", "DOUT PF14, SCK PE13", 250),
            (40, "us : HC-SR04", "TRIG PD14, ECHO PD15\n(1k / 2k divider)", 330), (40, "btn : Button", "PF12, EXTI, pull-up", 410)]
    for x, n, pins, y in left:
        d.block(x, y - 22, 150, 44, n, "part", namesize=10.5)
        d.port(sx, y)
        d.port(190, y)
        d.line([(190, y), (sx, y)], end=None, label=pins, ldy=-5 if "\n" not in pins else -14, lsize=9.2)
    d.block(40, 50, 150, 44, "mot : NEMA 17", "part", namesize=10.5)
    d.line([(115, 148), (115, 94)], end="open", label="4 coil wires\n1A 1B 2A 2B", ldx=46, ldy=-8, lsize=9.2)
    d.block(40, 470, 150, 44, "lc : Load Cell 5 kg", "part", namesize=10.5)
    d.line([(40, 492), (22, 492), (22, 250), (40, 250)], end="open", label="E+ E-\nA+ A-", lpos=0.5, ldx=0, ldy=0, lsize=8.5)
    right = [(610, "cam : ESP32-CAM", "PC6 TX → IO14 (1 kΩ)\nPC7 RX ← IO15", 170), (610, "tof : VL53L0X", "I2C1 PB8 SCL,\nPB9 SDA  0x29", 250),
             (610, "rtc : DS3231", "I2C1 shared  0x68", 320), (610, "sd : microSD", "SPI1 PA5 PA6 PB5,\nCS PE11", 390),
             (610, "amp : MAX98357A", "I2S3 PC10 PC12 PA4", 460)]
    for x, n, pins, y in right:
        d.block(x, y - 22, 160, 44, n, "part", namesize=10.5)
        d.port(sx + sw, y)
        d.port(x, y)
        d.line([(sx + sw, y), (x, y)], end=None, label=pins, ldy=-5 if "\n" not in pins else -14, lsize=9.2)
    d.block(610, 50, 160, 44, "pc : Laptop", "external", namesize=10.5)
    d.line([(400, 140), (400, 72), (610, 72)], end=None, label="USART3 PD8 PD9 via ST-LINK USB", lpos=0.5, ldy=-5, lsize=9.2)
    d.block(300, 470, 200, 44, "led : LD1 LD2 LD3, PG14", "part", namesize=10.5)
    d.line([(400, 440), (400, 470)], end=None)
    d.line([(770, 192), (785, 192), (785, 30), (240, 30), (240, 50)], end=None, dash="4 3", stroke=GREY,
           label="WiFi to the AI server", lpos=0.4, ldy=-4, lsize=9.2)
    return d.svg()


# 8. Power tree -------------------------------------------------------------
def power():
    d = D(780, 330)
    d.frame(5, 5, 770, 320, "ibd [Block] Power Distribution")
    d.block(310, 34, 160, 48, "12 V wall adapter", "power source", namesize=11)
    d.text(480, 62, "2 A minimum, 3 A recommended", size=9.8, fill=GREY, anchor="start")
    d.block(120, 120, 170, 48, "DC jack, 12 V rail", "power bus", namesize=11)
    d.block(490, 120, 170, 48, "XL4015 buck, 5.0 V", "converter", namesize=11)
    d.line([(390, 82), (390, 104), (205, 104), (205, 120)], end="fill")
    d.line([(390, 104), (575, 104), (575, 120)], end="fill")
    d.line([(290, 144), (490, 144)], end="fill", label="12 V", ldy=-5)
    d.block(30, 210, 160, 50, "DRV8825 VMOT\n+ NEMA 17", "load", namesize=10.5)
    d.text(110, 274, "0.8 A peak", size=10, fill=GREY)
    d.line([(170, 168), (110, 210)], end="fill")
    for x, n, a in [(230, "NUCLEO-F439ZI", "0.2 A"), (370, "ESP32-CAM\n+ 470 µF", "0.5 A"), (510, "MAX98357A", "0.8 A"),
                    (650, "HC-SR04,\nmicroSD", "0.1 A")]:
        d.block(x, 210, 120, 50, n, "load", namesize=10.2)
        d.text(x + 60, 274, a + " peak", size=10, fill=GREY)
        d.line([(575, 168), (x + 60, 210)], end="fill")
    d.line([(290, 260), (290, 300), (330, 300)], end="fill", label="3.3 V LDO (500 mA)", lpos=0.5, ldy=-5)
    d.text(338, 304, "HX711, VL53L0X, DS3231, driver logic: about 0.05 A", size=10, anchor="start")
    return d.svg()



def power_chart():
    rows = [("MAX98357A (5 V)", 0.8), ("Stepper via DRV8825 (12 V)", 0.8), ("ESP32-CAM with WiFi (5 V)", 0.5),
            ("NUCLEO-F439ZI (5 V)", 0.2), ("Sensors, SD, RTC", 0.15)]
    return hbar(rows, unit=" A", maxv=1.0, labw=220, fmt="{:.2f}", accent_idx=(1,))


def cost_chart():
    rows = [("Boards (Nucleo, ESP32-CAM)", 210), ("Sensors", 65.7), ("Dispenser", 58.5), ("Sound and storage", 49),
            ("Tools (breadboards, wires)", 46.6), ("Power", 31), ("Button, LED, resistors", 3.5)]
    return hbar(rows, unit=" TND", maxv=240, labw=220, fmt="{:g}", accent_idx=(0,))


# 9. Deployment -------------------------------------------------------------
def deployment():
    d = D(780, 360)
    d.frame(5, 5, 770, 350, "Deployment diagram: Kibbly distributed configuration")
    def node(x, y, w, h, name, stereo, arts):
        d.add(f'<path d="M{x},{y + 12} L{x + 12},{y} L{x + w + 12},{y} L{x + w + 12},{y + h - 12} L{x + w},{y + h} M{x + w},{y + 12} L{x + w + 12},{y}" fill="#f6f6f6" stroke="{INK}"/>')
        d.rect(x, y + 12, w, h - 12, fill="#fff")
        d.text(x + w / 2, y + 30, f"«{stereo}»", size=10, fill=GREY)
        d.text(x + w / 2, y + 45, name, size=11.5, weight="bold")
        yy = y + 62
        for a in arts:
            d.rect(x + 10, yy, w - 20, 22, fill=LIGHT, stroke="#888")
            d.text(x + w / 2, yy + 15, a, size=10)
            yy += 27
    node(30, 40, 200, 140, "NUCLEO-F439ZI", "microcontroller", ["feeder_demo (main.c)", "bare metal, HAL", "STM32CubeIDE build"])
    node(290, 40, 200, 140, "ESP32-CAM", "microcontroller", ["esp32_feeder_link", "Arduino, PlatformIO", "HTTP client + web server"])
    node(550, 40, 200, 140, "Team laptop", "server node", ["kibbly_ai (FastAPI)", "YOLO11n, CLIP, DINOv2", "Ollama gemma3:4b"])
    node(160, 215, 200, 125, "Browser (Chrome)", "client", ["live 3D page (three.js)", "owner app (PWA)"])
    node(480, 215, 200, 125, "Cloud", "server node", ["Firebase (Firestore)", "GitHub Pages (app)"])
    d.line([(230, 110), (290, 110)], end=None, label="UART 115200", ldy=-5, lsize=9.8)
    d.line([(502, 110), (550, 110)], end=None, label="WiFi HTTP", ldy=-5, lsize=9.8)
    d.line([(130, 180), (220, 228)], end=None, label="USB serial\n(Web Serial)", ldx=-48, lsize=9.8)
    d.line([(640, 180), (600, 228)], end=None, label="HTTPS", ldx=30, lsize=9.8)
    d.line([(372, 280), (480, 280)], end=None, label="HTTPS", ldy=-5, lsize=9.8)
    return d.svg()


# 10. State machine of the implemented feeder --------------------------------
def state_machine():
    d = D(800, 470)
    d.frame(5, 5, 790, 460, "stm [Block] Feeder Control (implemented, stm32_feeder_demo)")
    d.initial(120, 48)
    d.line([(120, 55), (120, 70)], end="open")
    d.state(25, 70, 190, 62, "Starting", "entry / clocks, GPIO, UARTs\ndo / PING camera (≤ 25 s)")
    d.state(300, 70, 210, 62, "Watching", "do / sonar every 70 ms,\nreport D every 500 ms, blink")
    d.line([(215, 92), (300, 92)], end="open", label="/ new_day()", ldy=-6, lsize=9.5)
    d.state(300, 200, 210, 62, "Asking Camera", "entry / send PHOTO,<meal dog>\ndo / wait for DOG (≤ 12 s)")
    d.line([(420, 132), (420, 200)], end="open", label="distance < 25 cm\nfor 0.3 s", ldx=50, ldy=-8, lsize=9.5)
    d.line([(340, 200), (340, 132)], end="open", label="nothing / wait 2 s\nerror / blink 5 s", ldx=-58, ldy=-8, lsize=9.5)
    d.state(570, 200, 210, 62, "Dispensing", "entry / EN low, DIR set\ndo / 3200 steps at 800 Hz")
    d.line([(510, 220), (570, 220)], end="open", label="serve", ldy=-6, lsize=9.5)
    d.line([(485, 262), (485, 282), (505, 282), (505, 262)], end="open")
    d.text(512, 284, "wait [tries < 3]\n/ retry in 2 s", size=9.5, anchor="start")
    d.state(570, 345, 210, 62, "Rechecking", "entry / wait 1 s\ndo / 3 sonar samples")
    d.line([(675, 262), (675, 345)], end="open", label="STOP / EN high,\nserved += 20 g", ldx=52, ldy=-8, lsize=9.5)
    d.line([(600, 345), (600, 325), (455, 325), (455, 262)], end="open", label="still present [served < 60 g]", lpos=0.5, ldy=-5, lsize=9.5)
    d.line([(780, 370), (788, 370), (788, 112), (510, 112)], end="open", label="dog left", lpos=0.2, ldy=-5, lsize=9.5)
    d.state(300, 345, 210, 62, "Waiting Clear", "do / until > 30 cm for 1.5 s\n(at most 8 s)")
    d.line([(570, 390), (510, 390)], end="open", label="[served = 60 g]\n/ meal_done()", ldy=14, lsize=9.5)
    d.line([(390, 262), (390, 345)], end="open", label="block / red LED\nunknown_portion /\n800 steps once", ldx=-58, ldy=-14, lsize=9.5)
    d.line([(300, 376), (255, 376), (255, 120), (300, 120)], end="open", label="bowl clear\nor 8 s", lpos=0.72, ldx=-30, lsize=9.5)
    d.note(25, 270, 200, 74, "In Watching, the blue button\nB1 starts a new day:\nmeal_index = 0, every dog\nmay eat again.", size=9.5)
    d.text(400, 450, "Guards in brackets, actions after the slash. Times are the constants of main.c.", size=10, fill=GREY)
    return d.svg()


# 11. Target state machine ---------------------------------------------------
def state_machine_target():
    d = D(800, 390)
    d.frame(5, 5, 790, 380, "stm [Block] Feeder Control (target design with schedule, scale and offline mode)")
    S = {"Boot": (20, 50), "Idle": (190, 50), "CheckTank": (360, 50), "Calling": (530, 50),
         "JamAlert": (20, 160), "Dispensing": (190, 160), "Recognizing": (360, 160), "WaitPresence": (530, 160),
         "Settling": (190, 280), "Logging": (360, 280), "UnknownPortion": (530, 280)}
    for n, (x, y) in S.items():
        d.state(x, y, 140, 44, n)
    d.initial(90, 34)
    d.line([(90, 41), (90, 50)], end="open")
    def L(pts, lab="", **k):
        d.line(pts, end="open", label=lab or None, lsize=9, **k)
    L([(160, 66), (190, 66)])
    L([(330, 72), (360, 72)], "meal time", ldy=-6)
    L([(500, 72), (530, 72)], "food", ldy=-6)
    L([(430, 50), (430, 36), (260, 36), (260, 50)], "tank empty", ldy=-4)
    L([(580, 94), (580, 160)], "call played", ldx=-34)
    L([(650, 160), (650, 94)], "no dog after\n5 or 10 min", ldx=36, ldy=-8)
    L([(530, 176), (500, 176)], "< 25 cm", ldy=-6)
    L([(500, 194), (530, 194)])
    d.text(515, 216, "wrong dog\nor none", size=9)
    L([(360, 182), (330, 182)], "called dog", ldy=-6)
    L([(190, 182), (160, 182)], "no gain ×3", ldy=-6)
    L([(90, 160), (90, 130), (250, 130), (250, 94)], "ALERT jam", lpos=0.5)
    d.line([(225, 204), (225, 222), (200, 222), (200, 204)], end="open")
    d.text(150, 234, "burst, dog stays", size=9)
    L([(290, 204), (290, 280)], "portion done\nor dog left", ldx=40, ldy=-8)
    L([(330, 302), (360, 302)], "2 min", ldy=-6)
    L([(480, 204), (480, 245), (600, 245), (600, 280)], "unknown dog", lpos=0.5)
    L([(530, 302), (500, 302)], "≤ 20 g", ldy=-6)
    L([(450, 324), (450, 350), (720, 350), (720, 72), (670, 72)], "next dog", lpos=0.5)
    L([(390, 324), (390, 362), (175, 362), (175, 86), (190, 86)], "all dogs done", lpos=0.3)
    return d.svg()


# 12. Object structuring (class diagram) ------------------------------------
def classes():
    d = D(800, 430)
    d.frame(5, 5, 790, 420, "bdd [Package] Feeder Control Software: Object Structuring")
    d.block(300, 160, 200, 96, "FeederControl", "state dependent control",
            comps=[("", ["visit()", "meal_done(), new_day()"])])
    objs = [
        (20, 30, "PresenceSensorInput", "input", ["distance_mm()", "still_present()", "wait_until_clear()"]),
        (20, 175, "ButtonInput", "input", ["B1 PC13 polled"]),
        (20, 290, "CameraLinkProxy", "proxy", ["ask_camera()", "link_check()", "read_line() USART6"]),
        (590, 30, "MotorOutput", "output", ["dispense(steps, why)", "STEP, DIR, EN"]),
        (590, 165, "StatusLedOutput", "output", ["led(pin, on)"]),
        (590, 270, "MonitorOutput", "output", ["put(), print_number()", "USART3: D, P, FEED,", "STOP, AI, INFO lines"]),
        (300, 30, "MealPlan", "entity", ["MEAL_ORDER[]", "MEAL_GRAMS = 60", "BURST_GRAMS = 20"]),
        (300, 320, "MealProgress", "entity", ["meal_index", "served_grams", "unknown_given"]),
    ]
    for x, y, n, st, ops in objs:
        d.block(x, y, 190, 34 + 14 + 13 * len(ops), n, st, comps=[("", ops)], namesize=11.5)
    d.block(590, 364, 190, 56, "Timebase", "timer", comps=[("", ["SysTick 1 ms, DWT cycle µs"])], namesize=11)
    links = [((210, 80), (300, 180)), ((210, 200), (300, 210)), ((210, 330), (300, 240)), ((500, 180), (590, 70)),
             ((500, 210), (590, 190)), ((500, 240), (590, 300)), ((400, 112), (400, 160)), ((400, 256), (400, 320)),
             ((500, 250), (590, 392))]
    for a, b in links:
        d.line([a, b], end="open")
    return d.svg()


# 13. Sequence diagram: serve ------------------------------------------------
def seq_serve():
    lif = [("Dog", 60, "actor"), (":PresenceSensor\nInput", 170, ""), (":FeederControl", 300, ""), (":CameraLink\n(ESP32-CAM)", 435, ""),
           (":AI Server", 560, ""), (":MotorOutput", 690, "")]
    d = D(780, 620)
    d.frame(5, 5, 770, 610, "sd Serve Meal (main sequence, measured 17 Dec 2026)")
    for n, x, k in lif:
        if k == "actor":
            d.actor(x, 30, n, s=0.7)
            top = 92
        else:
            d.rect(x - 58, 36, 116, 40, fill="#fff")
            d.text(x, 52 if "\n" in n else 60, n, size=10.5)
            top = 76
        d.add(f'<line x1="{x}" y1="{top}" x2="{x}" y2="600" stroke="{GREY}" stroke-dasharray="5 4"/>')
    def act(x, y1, y2):
        d.rect(x - 5, y1, 10, y2 - y1, fill=ACC_L)
    act(300, 140, 540)
    d.rect(150, 160, 620, 380, fill="none", stroke=INK)
    d.add(f'<path d="M150,160 L196,160 L196,172 L188,180 L150,180 z" fill="#fff" stroke="{INK}"/>')
    d.text(160, 175, "loop", size=10, anchor="start", weight="bold")
    d.text(206, 176, "[same dog at the bowl and served < 60 g]", size=10, anchor="start")
    m = [
        (60, 170, 110, "1: comes closer than 25 cm", "open"),
        (170, 300, 140, "2: present (held 0.3 s)", "open"),
        (300, 435, 200, "3: PHOTO,biscuit", "open"),
        (435, 300, 225, "4: OK", "open"),
        (435, 560, 250, "5: POST /recognize, JPEG", "open"),
        (560, 435, 285, "6: biscuit 0.86 serve", "open"),
        (435, 300, 310, "7: DOG,biscuit,86,serve", "open"),
        (300, 435, 333, "8: OK", "open"),
        (300, 690, 365, "9: dispense(3200 steps, serve)", "fill"),
        (690, 300, 445, "10: STOP (4.06 s later)", "open"),
        (300, 170, 475, "11: still_present() after 1 s", "open"),
        (170, 300, 505, "12: yes, 18 cm", "open"),
    ]
    for a, b, y, lab, end in m:
        dash = "5 3" if lab.split(":")[1].strip().startswith(("OK", "biscuit", "DOG", "STOP", "yes")) else None
        d.line([(a, y), (b, y)], end=end, dash=dash, label=lab, ldy=-5, lsize=10)
    act(690, 365, 445)
    act(435, 200, 333)
    act(560, 250, 285)
    d.text(572, 272, "0.3 to 0.9 s", size=9.5, fill=GREY, anchor="start")
    d.text(460, 565, "Per loop: one 20 g burst, about 5.9 s. After the loop: meal_done(), then wait until the bowl is clear.", size=10)
    d.text(460, 585, "Measured on 17 December 2026: photo, WiFi and AI answered in 0.6 s (DOG,biscuit,86,serve).", size=10, fill=GREY)
    return d.svg()


# 14. Sequence diagram: alternatives -----------------------------------------
def seq_alt():
    d = D(780, 420)
    d.frame(5, 5, 770, 410, "sd Serve Meal (alternative sequences)")
    lif = [(":FeederControl", 120), (":CameraLink", 330), (":MotorOutput", 520), (":StatusLed", 680)]
    for n, x in lif:
        d.rect(x - 60, 34, 120, 30, fill="#fff")
        d.text(x, 54, n, size=10.5)
        d.add(f'<line x1="{x}" y1="64" x2="{x}" y2="400" stroke="{GREY}" stroke-dasharray="5 4"/>')
    d.rect(30, 80, 735, 310, fill="none")
    d.add(f'<path d="M30,80 L70,80 L70,92 L62,100 L30,100 z" fill="#fff" stroke="{INK}"/>')
    d.text(38, 95, "alt", size=10, anchor="start", weight="bold")
    rows = [(110, "[DOG,mochi,89,block]", [(330, 120, "DOG ... block"), (120, 680, "red LED on, wait until clear, LED off")]),
            (175, "[DOG,unknown,30,unknown_portion]", [(330, 120, "DOG ... unknown_portion"), (120, 520, "dispense(800 steps) once per meal")]),
            (240, "[DOG,none,0,nothing]", [(330, 120, "DOG ... nothing"), (120, 120, "")]),
            (290, "[DOG,x,y,wait] and tries < 3", [(330, 120, "DOG ... wait"), (120, 330, "PHOTO again after 2 s")]),
            (345, "[no answer within 12 s]", [(120, 680, "NOFEED,error: red LED blinks 5 s, no food")])]
    for i, (y, guard, msgs) in enumerate(rows):
        if i:
            d.add(f'<line x1="30" y1="{y - 18}" x2="765" y2="{y - 18}" stroke="{INK}" stroke-dasharray="6 4"/>')
        d.text(40, y, guard, size=10, anchor="start", italic=True)
        yy = y + 14
        for a, b, lab in msgs:
            if a == b:
                d.text(140, yy - 8, "pause 2 s, back to Watching", size=10, anchor="start")
                continue
            d.line([(a, yy), (b, yy)], end="open", dash="5 3" if a == 330 else None, label=lab, ldy=-4, lsize=10)
            yy += 22
    return d.svg()


# 15. Activity: decision at the bowl ------------------------------------------
def activity():
    d = D(780, 430)
    d.frame(5, 5, 770, 420, "act [Activity] Decide at the Bowl (AI server rule + STM32)")
    d.initial(390, 40)
    d.action(300, 58, 180, 36, "Take 2 photos, find the dog\n(YOLO11n, CLIP scene check)")
    d.line([(390, 47), (390, 58)], end="open")
    d.action(300, 112, 180, 36, "Describe: DINOv2 vector\n+ learned 384 × 384 layer")
    d.line([(390, 94), (390, 112)], end="open")
    d.decision(390, 180)
    d.line([(390, 148), (390, 168)], end="open")
    d.line([(378, 180), (110, 180), (110, 222)], end="open", label="[no dog found]", lpos=0.5, lsize=9.8)
    d.action(40, 222, 140, 36, "nothing")
    d.line([(390, 192), (390, 210)], end="open")
    d.decision(390, 222)
    d.line([(402, 222), (650, 222), (650, 262)], end="open", label="[score < 0.485]", lpos=0.5, lsize=9.8)
    d.action(570, 262, 160, 44, "unknown_portion\n(≤ 20 g, once per meal)")
    d.line([(390, 234), (390, 258)], end="open", label="[score ≥ 0.485]", ldx=50, lsize=9.8)
    d.decision(390, 270)
    d.line([(378, 270), (250, 270), (250, 300)], end="open", label="[lead < 0.08]", lpos=0.5, lsize=9.8)
    d.action(190, 300, 120, 36, "wait (look again)")
    d.line([(390, 282), (390, 308)], end="open")
    d.decision(390, 320)
    d.line([(402, 320), (520, 320), (520, 352)], end="open", label="[other home dog or\nno meal running]", lpos=0.5, ldy=-14, lsize=9.8)
    d.action(460, 352, 120, 36, "block")
    d.line([(390, 332), (390, 352)], end="open")
    d.text(384, 347, "[this meal's dog]", size=9.8, anchor="end")
    d.action(330, 352, 120, 36, "serve", fill=ACC_L)
    d.final(390, 405)
    d.line([(390, 388), (390, 396)], end="open")
    d.note(580, 50, 180, 70, "Rule lives in the AI server\n(engines/serving.py). The\nSTM32 only follows the\naction; it never compares\npercentages.", size=9.5)
    return d.svg()


# 16. Task architecture -------------------------------------------------------
def tasks_now():
    d = D(780, 260)
    d.frame(5, 5, 770, 250, "Concurrency today: one cyclic executive (task inversion of six logical tasks)")
    d.rect(40, 40, 700, 140, fill=ACC_L)
    d.text(390, 60, "«swSchedulableResource» «periodic» Main Loop task (super loop, no RTOS)", size=11.5, weight="bold")
    cells = ["Poll button\nB1", "Sonar sample\n70 ms period", "Report D\nevery 500 ms", "Blink LD2\nevery 500 ms",
             "Presence filter\n0.3 s hold", "visit(): camera,\nmotor, recheck"]
    x = 55
    for c in cells:
        d.action(x, 80, 104, 46, c, size=10)
        x += 113
    for i in range(5):
        d.line([(159 + i * 113, 103), (168 + i * 113, 103)], end="open")
    d.text(390, 160, "Everything runs in order; visit() blocks the loop for one full burst (4.06 s) and the camera wait (≤ 12 s).", size=10)
    d.text(390, 205, "Interrupts used: SysTick only (HAL_GetTick, 1 ms). Busy waits use the DWT cycle counter for microsecond timing.", size=10, fill=GREY)
    d.text(390, 225, "UART input is polled from the status register (RXNE, ORE) with a line buffer: no DMA and no receive interrupt.", size=10, fill=GREY)
    return d.svg()


def tasks_target():
    d = D(800, 440)
    d.frame(5, 5, 790, 430, "Target concurrent task architecture (FreeRTOS on the STM32F439ZI)")
    def task(x, y, w, n, st, pr):
        d.rect(x, y, w, 58, fill="#fff", sw=1.6)
        d.rect(x + 4, y + 4, w - 8, 50, fill="none", sw=0.6)
        d.text(x + w / 2, y + 20, st, size=9.5, fill=GREY)
        d.text(x + w / 2, y + 36, n, size=11.5, weight="bold")
        d.text(x + w / 2, y + 50, pr, size=9.5, fill=ACC)
    task(300, 180, 200, "Feeder Control", "«demand» «state dependent control»", "priority 5")
    task(30, 40, 200, "Presence Input", "«periodic» «input» 70 ms", "priority 4")
    task(30, 180, 200, "Scale Input", "«periodic» «input» 100 ms", "priority 6")
    task(30, 320, 200, "Button Input", "«event driven» «input» EXTI", "priority 3")
    task(570, 40, 200, "Camera Link", "«event driven» «proxy» UART IRQ", "priority 7 (lowest)")
    task(570, 180, 200, "Motor Output", "«demand» «output» TIM1 PWM", "priority 1 (highest)")
    task(570, 320, 200, "Audio + Log Output", "«demand» «output» I2S DMA, UART DMA", "priority 2")
    def q(x, y):
        d.rect(x - 14, y - 7, 28, 14, fill=LIGHT)
        d.add(f'<line x1="{x - 5}" y1="{y - 7}" x2="{x - 5}" y2="{y + 7}" stroke="{INK}"/><line x1="{x + 4}" y1="{y - 7}" x2="{x + 4}" y2="{y + 7}" stroke="{INK}"/>')
    for a, b, lab in [((230, 70), (300, 195), "present"), ((230, 210), (300, 210), "grams"), ((230, 350), (300, 225), "new day")]:
        d.line([a, b], end="open", label=lab, lsize=9.5, ldy=-6)
    d.line([(500, 195), (570, 70)], end="open", label="PHOTO", lsize=9.5, lpos=0.4, ldx=-8)
    d.line([(570, 85), (500, 205)], end="open", label="DOG", lsize=9.5, lpos=0.6, ldx=14, dash="5 3")
    d.line([(500, 215), (570, 210)], end="open", label="burst(n)", lsize=9.5, ldy=-6)
    d.line([(570, 225), (500, 228)], end="open", label="done", lsize=9.5, ldy=14, dash="5 3")
    d.line([(500, 232), (570, 350)], end="open", label="play, log", lsize=9.5, lpos=0.5, ldx=10)
    q(400, 160)
    d.line([(400, 167), (400, 180)], end="open")
    d.text(400, 148, "event queue (FreeRTOS)", size=9.5, fill=GREY)
    d.text(400, 420, "Asynchronous messages: solid arrows. Replies: dashed. Rate monotonic priorities from Table 9.4.", size=10, fill=GREY)
    return d.svg()


# 17. Timing diagram: STEP / DIR / EN ---------------------------------------
def timing_step():
    d = D(780, 290)
    d.frame(5, 5, 770, 280, "Timing diagram: one burst on the DRV8825 (measured constants of main.c)")
    sig = [("EN (PF15)", 60), ("DIR (PF13)", 110), ("STEP (PE9)", 160), ("USART3 TX", 210)]
    for n, y in sig:
        d.text(95, y + 4, n, size=10.5, anchor="end")
    x0 = 110
    d.add(f'<polyline points="{x0},48 140,48 140,72 720,72 720,48 760,48" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    d.add(f'<polyline points="{x0},122 142,122 142,98 760,98" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    pts = [(x0, 172), (150, 172)]
    x = 150
    period = 24
    for i in range(23):
        hi = period / 2
        lo = period / 2 + (22 if i == 11 else 0)
        pts += [(x, 148), (x + hi, 148), (x + hi, 172), (x + hi + lo, 172)]
        x += hi + lo
    pts += [(760, 172)]
    d.add(f'<polyline points="{" ".join(f"{a},{b}" for a, b in pts)}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    xb = 150 + 12 * 24 - 12
    d.rect(xb + 12, 200, 22, 18, fill=ACC_L)
    d.text(xb + 23, 213, "P,40", size=8.5)
    d.add(f'<polyline points="{x0},210 {xb + 12},210" stroke="{INK}" stroke-width="1.4"/><polyline points="{xb + 34},210 760,210" stroke="{INK}" stroke-width="1.4"/>')
    d.line([(150, 236), (174, 236)], end="open", start="open")
    d.text(162, 252, "1.25 ms", size=9.5)
    d.text(162, 265, "(625 + 625 µs)", size=9)
    d.line([(xb + 12, 236), (xb + 46, 236)], end="open", start="open")
    d.text(xb + 29, 252, "1.94 ms: the low half", size=9.5)
    d.text(xb + 29, 265, "waits for 8 bytes (694 µs)", size=9)
    d.text(126, 40, "5 µs DIR setup", size=9.5, anchor="start", fill=GREY)
    d.text(600, 40, "EN high after 3200 steps: motor free and cool", size=9.5, fill=GREY)
    return d.svg()


def timing_sonar():
    d = D(780, 220)
    d.frame(5, 5, 770, 210, "Timing diagram: one HC-SR04 measurement (dog at 18 cm)")
    d.text(95, 64, "TRIG (PD14)", size=10.5, anchor="end")
    d.text(95, 124, "ECHO (PD15)", size=10.5, anchor="end")
    d.add('<polyline points="110,72 140,72 140,48 160,48 160,72 760,72" fill="none" stroke="#1a1a1a" stroke-width="1.6"/>')
    d.add('<polyline points="110,132 300,132 300,108 470,108 470,132 760,132" fill="none" stroke="#1a1a1a" stroke-width="1.6"/>')
    d.line([(140, 86), (160, 86)], end="open", start="open")
    d.text(150, 100, "10 µs", size=9.5)
    d.line([(160, 150), (300, 150)], end="open", start="open")
    d.text(230, 166, "8 pulses at 40 kHz sent,\nthen ECHO rises", size=9.5)
    d.line([(300, 150), (470, 150)], end="open", start="open")
    d.text(385, 166, "1044 µs: 18 cm × 58 µs/cm", size=9.5)
    d.line([(470, 150), (760, 150)], end="open", start="open")
    d.text(615, 166, "rest of the 70 ms period (old echoes die out)", size=9.5)
    d.text(390, 198, "Time outs: no rising edge in 30 ms or pulse longer than 25 ms → no reading. Distance mm = echo µs × 10 / 58.", size=10, fill=GREY)
    return d.svg()


# 18. Event sequence timeline (latency) -------------------------------------
def latency():
    d = D(780, 300)
    d.frame(5, 5, 770, 290, "Event sequence analysis: dog arrives → first auger step (typical case)")
    rows = [("Sonar sampling (70 ms period)", 0, 70, "#b9b9b9"), ("Presence hold filter", 0, 300, "#9a9a9a"),
            ("UART PHOTO,biscuit (14 B)", 370, 372, ACC), ("Camera capture, 2 photos", 372, 622, "#7a7a7a"),
            ("WiFi + AI recognition", 622, 1000, "#5a5a5a"), ("UART DOG line (21 B)", 1000, 1002, ACC),
            ("Parse, EN low, DIR, 5 µs", 1002, 1003, ACC), ("First STEP edge", 1003, 1004, ACC)]
    x0, x1 = 230, 750
    scale = (x1 - x0) / 1100
    for t in range(0, 1101, 100):
        x = x0 + t * scale
        d.add(f'<line x1="{x:.1f}" y1="34" x2="{x:.1f}" y2="245" stroke="#ececec"/>')
        d.text(x, 260, f"{t}", size=9.5, fill=GREY)
    d.text(490, 278, "time since the dog came within 25 cm (ms)", size=10, fill=GREY)
    for i, (n, a, b, c) in enumerate(rows):
        y = 40 + i * 25
        d.text(x0 - 8, y + 13, n, size=10.2, anchor="end")
        w = max(3, (b - a) * scale)
        d.rect(x0 + a * scale, y + 2, w, 16, fill=c, stroke="none", sw=0)
    d.text(x0 + 1003 * scale - 6, 232, "≈ 1.0 s", size=10.5, weight="bold", anchor="end")
    return d.svg()


# 19. Recognition charts -----------------------------------------------------
def recog_chart():
    return vbar(["CLIP, 1 photo", "DINOv2, 1 photo", "DINOv2 + layer", "Look-alike homes"],
                [("Right dog accepted", [17.9, 77.2, 91.3, 86.6]), ("Wrong dog accepted", [None, 0.2, 0.0, 0.0])],
                w=640, h=270, colors=["#8d8d8d", ACC], valfmt="{:g}")


def live_chart():
    return vbar(["Run 1 (16 Nov)", "Run 2 (16 Nov)", "Run 3 (17 Dec)"],
                [("Biscuit", [100, 75, 100]), ("Mochi", [50, 100, 100]), ("Unknown dog", [50, 100, 100]),
                 ("All 12 checks", [67, 92, 100])],
                w=640, h=270, colors=["#c4c4c4", "#9a9a9a", "#6e6e6e", ACC])


# 20. Gantt -------------------------------------------------------------------
def gantt():
    d = D(780, 352)
    d.frame(5, 5, 770, 342, "Project timeline (from the Git history, 2 November to 17 December 2026)")
    import datetime as dt
    s = dt.date(2026, 11, 2)
    e = dt.date(2026, 12, 24)
    x0, x1 = 240, 760
    sc = (x1 - x0) / (e - s).days
    for k in range(0, (e - s).days + 1, 7):
        x = x0 + k * sc
        dd = s + dt.timedelta(days=k)
        d.add(f'<line x1="{x:.1f}" y1="36" x2="{x:.1f}" y2="312" stroke="#ececec"/>')
        d.text(x, 326, dd.strftime("%d %b"), size=9.5, fill=GREY)
    rows = [("Spec, data schemas, AI architecture", "2026-11-02", "2026-11-11", "#9a9a9a"),
            ("Step 1: hardware list", "2026-11-09", "2026-11-24", "#9a9a9a"),
            ("Step 2: system architecture", "2026-11-10", "2026-11-28", "#9a9a9a"),
            ("Step 4: wiring list, 11 circuits", "2026-11-14", "2026-11-28", "#9a9a9a"),
            ("AI recognition, reports, chat", "2026-11-09", "2026-11-30", "#7a7a7a"),
            ("Owner app (PWA)", "2026-11-28", "2026-11-30", "#7a7a7a"),
            ("Step 3: component tests", "2026-11-30", "2026-12-17", ACC),
            ("3D model: auger, tube, scale", "2026-12-16", "2026-12-16", "#7a7a7a"),
            ("3D printing", "2026-12-16", "2026-12-20", "#c4c4c4"),
            ("Step 5: firmware, full chain", "2026-12-17", "2026-12-17", ACC),
            ("Step 6: integration tests", "2026-12-10", "2026-12-17", ACC),
            ("Live 3D page", "2026-12-17", "2026-12-17", "#7a7a7a")]
    for i, (n, a, b, c) in enumerate(rows):
        y = 40 + i * 22
        da = dt.date.fromisoformat(a)
        db = dt.date.fromisoformat(b)
        d.text(x0 - 8, y + 12, n, size=10.2, anchor="end")
        d.rect(x0 + (da - s).days * sc, y + 2, max(5, ((db - da).days + 1) * sc), 14, fill=c, stroke="none", sw=0)
    xd = x0 + (dt.date(2026, 12, 17) - s).days * sc
    d.add(f'<line x1="{xd:.1f}" y1="36" x2="{xd:.1f}" y2="312" stroke="{ACC}" stroke-dasharray="4 3"/>')
    d.text(xd - 4, 308, "first full chain run", size=9.5, fill=ACC, anchor="end")
    return d.svg()


def portion_geom():
    d = D(780, 230)
    d.frame(5, 5, 770, 220, "Auger geometry and portion model (side section)")
    x0, y0 = 70, 115
    d.rect(x0, y0 - 40, 600, 80, fill="#f4f4f4", stroke=GREY)
    d.rect(x0, y0 - 8, 600, 16, fill="#d9d9d9", stroke=INK)
    for i in range(16):
        x = x0 + 20 + i * 37.5
        d.add(f'<line x1="{x}" y1="{y0 - 34}" x2="{x + 18}" y2="{y0 + 34}" stroke="{INK}" stroke-width="2.2"/>')
    d.rect(x0 + 20, y0 - 64, 75, 24, fill="#fff", stroke=INK)
    d.text(x0 + 57, y0 - 48, "hopper inlet", size=9.5)
    d.rect(x0 + 470, y0 + 40, 55, 22, fill="#fff", stroke=INK)
    d.text(x0 + 497, y0 + 55, "outlet", size=9.5)
    d.rect(x0 - 50, y0 - 21, 50, 42, fill="#bdbdbd", stroke=INK)
    d.text(x0 - 25, y0 + 4, "NEMA\n17", size=9)
    d.line([(x0 + 95, y0 + 52), (x0 + 132, y0 + 52)], end="open", start="open")
    d.text(x0 + 113, y0 + 68, "pitch 40 mm", size=9.5)
    d.line([(x0 + 640, y0 - 25), (x0 + 640, y0 + 25)], end="open", start="open")
    d.text(x0 + 648, y0 + 4, "Ø 50 / core 16,\nbore 54 mm", size=9.5, anchor="start")
    d.text(390, 210, "1 turn = 3200 microsteps = 1 pitch of kibble moved: firmware assumes 20 g per turn (to calibrate with the scale).", size=10, fill=GREY)
    return d.svg()
