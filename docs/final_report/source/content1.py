"""Report text, part 1: introduction, problem, requirements, structure, mechanics."""
from doc import chapter, section, sub, fig, img, table, usecase_box
import figures as F
import os

K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))


def part1():
    h = []
    a = h.append

    # ------------------------------------------------------------ Chapter 1
    a(chapter("Introduction"))
    a(section("The Challenge"))
    a("""<p>Feeding one dog is simple. Feeding two or more dogs in the same home is not. Dogs eat at different
speeds, need different portions and follow different diets, but they share the same kitchen floor. A young, fast
dog finishes its own bowl and then walks over to the bowl of a slower or older dog. The owner, who is usually at
work during the day, comes home to two empty bowls and has no way to know who ate what. Over weeks, one dog gains
weight and the other loses it, and the problem is only noticed at the veterinarian.</p>
<p>The Association for Pet Obesity Prevention reported in its 2022 survey that 59 % of dogs in the United States
are overweight or obese [12]. Portion control is the first tool against this, and it breaks down exactly in
multi-dog homes, because a bowl on the floor cannot tell which dog is eating from it.</p>
<p><b>Kibbly</b> is a smart dog feeder that solves this. It recognizes each dog with a camera, serves each dog
its own portion in small bursts while that dog stays at the bowl, refuses food to a dog whose meal it is not,
refuses "seconds" to a dog that has already eaten, and reports every meal to the owner. Its slogan sums up the
goal: <i>Knows every dog. Feeds every dog.</i></p>""")
    a(section("Kibbly as a Real-Time Embedded System"))
    a("""<p>Following Gomaa [1, ch. 1], a real-time embedded system is a system that interacts with its physical
environment through sensors and actuators and must answer within time limits. Kibbly has all the characteristics
listed there:</p>
<ol>
<li><b>Embedded:</b> the control software runs on an STM32F439ZI microcontroller inside the feeder, with no
operating system and no user interface other than a button and three LEDs.</li>
<li><b>Interaction with the environment:</b> an ultrasonic sensor watches the bowl, a camera takes photos, a
stepper motor turns an auger that pushes kibble, and a load cell (designed) weighs the bowl.</li>
<li><b>Timing constraints:</b> the motor must receive a step pulse every 1.25 ms with stable timing, the
ultrasonic echo must be timed to the microsecond, and a dog at the bowl must start receiving food within about
two seconds, before it loses interest.</li>
<li><b>Reactive and state dependent behavior:</b> what the feeder does when a dog arrives depends on whose meal it
is, how much has been served and whether the dog has already eaten.</li>
<li><b>Distributed:</b> the decision combines three processors (STM32, ESP32-CAM, AI server on a laptop)
connected by UART and WiFi, so it is also a small cyber-physical system [1, sec. 1.5].</li>
<li><b>Safety critical in a small way:</b> a motor left enabled heats up, a feeder that serves the wrong dog
harms the very animal it should protect, and an animal must never be fed without control when the camera fails.</li>
</ol>""")
    a(section("Objectives of the Prototype"))
    a("""<p>The six week prototype had to demonstrate a feeder that <b>feeds, recognizes and reports</b>. The
objectives set by the team at the start (2 November 2026) were:</p>
<ol>
<li>Recognize two known dogs and reject an unknown one.</li>
<li>Dispense the right portion for the recognized dog and refuse seconds.</li>
<li>Play a chime or the dog's recorded name at mealtime.</li>
<li>Report each meal to the owner's app, for example "Biscuit ate 60 g".</li>
<li>Provide generative AI features in the app: a feeding plan generator, daily meal reports and a chat assistant.</li>
</ol>
<p>Objectives 1, 2 and 5 are met and demonstrated; the complete chain "dog at the bowl, photo, AI decision, motor
turns" ran for the first time on 17 December 2026, and six of the ten components have passed their individual
tests, including the load cell that will weigh each meal. Objectives 3 and 4 are fully designed and wired on paper
and are the next firmware steps (Chapter 12).</p>""")
    a(section("Real-World Applications"))
    a(table("Where a feeder that knows every dog is useful", ["Setting", "Problem today", "What Kibbly brings"], [
        ["Homes with two to four dogs", "Food stealing, no idea who ate what", "Per dog portions, blocking, meal diary"],
        ["Senior or sick dogs", "Special diets eaten by the other dogs", "Only the right dog gets the diet food"],
        ["Weight loss plans from a vet", "Owner cannot prove the plan is followed", "Exact grams served per dog, per day"],
        ["Pet sitters and dog hotels", "Many dogs, one person, mistakes", "Recognition replaces memory; logs for the owner"],
        ["Shelters and rescue centers", "Unknown dogs, varying intake", "Unknown dog portion and alerts with a photo"],
        ["Busy owners", "Meals at fixed times while away", "Schedule, calling order and reports in the app"],
    ], widths=["24%", "34%", "42%"]))
    a("""<p>Kibbly is also a business project (BEAR: Business, Embedded, AI, Research). The prototype tank holds 1 kg
of kibble; the planned commercial range goes from 1 kg to 4 kg. The bill of materials of the prototype electronics
is about 418 TND (Section 4.9), which is in the range of mid market automatic feeders that cannot recognize
dogs at all.</p>""")
    a(section("Team and Roles"))
    a(table("Team members and responsibilities", ["Member", "Role", "Main work in this project"], [
        ["Youssef Bousnina", "Embedded and Hardware Lead", "System and hardware architecture, pin plan, wiring of the 11 circuits, 3D models of the dispenser and scale, live 3D monitor"],
        ["Hedi Ennaifer", "Hardware and Electrical Lead", "Parts, electrical wiring, power, motor driver setup"],
        ["Zaineb Sassi", "AI and Data Lead", "AI server (recognition, nutrition, reports, chat), ESP32-CAM link firmware, autonomous feeder demo"],
        ["Moetaz El Ouaer", "Web App and Connectivity Lead", "Owner app, connectivity, component tests of the motor and the ultrasonic sensor"],
    ], widths=["20%", "27%", "53%"]))
    a(section("Method and Organization of the Report"))
    a("""<p>The design follows the <b>COMET/RTE</b> method of Gomaa [1, ch. 4], which starts from a systems
engineering view of the whole hardware and software system and then refines the software, using <b>SysML</b> for
the system level models [2] and UML with the MARTE stereotypes for the software. The chapters follow the order of
the case studies in [1, ch. 19 to 23]:</p>""")
    a(table("Report structure and the COMET/RTE activity behind each chapter", ["Chapter", "Content", "COMET/RTE activity"], [
        ["2", "Problem description", "Problem statement"],
        ["3", "Requirements, use cases", "Requirements modeling (SysML requirements, use case model)"],
        ["4", "Structural modeling, hardware architecture, power, cost", "Structural modeling, hardware/software boundary"],
        ["5", "Mechanical design of the dispenser", "Hardware design (physical blocks)"],
        ["6", "State machines, object structuring, interactions", "Analysis modeling"],
        ["7", "Software architecture, tasks, protocol, AI server", "Design modeling"],
        ["8", "Detailed design of the firmware", "Detailed software design"],
        ["9", "Timing and schedulability", "Performance analysis"],
        ["10", "Tests and results", "Incremental integration and testing"],
        ["11", "Challenges, quality attributes, limitations", "Quality attributes"],
        ["12", "Conclusion and future work", "Evolution of the design"],
    ], widths=["12%", "44%", "44%"]))

    # ------------------------------------------------------------ Chapter 2
    a(chapter("Problem Description"))
    a("""<p>This chapter states the problem in the style of [1, sec. 19.1]: what the system senses, what it controls
and which rules it must follow.</p>""")
    a(section("Problem Statement"))
    a("""<p>Kibbly is a dog feeder placed on the floor of a home with one to four dogs. It has a hopper that holds
dry kibble, a horizontal auger turned by a stepper motor that pushes kibble from the hopper to an outlet, and a
bowl under the outlet that sits on a load cell. An ultrasonic distance sensor and a camera both face the space in
front of the bowl. A push button and LEDs give the owner a minimal local interface; everything else is done from a
web app.</p>
<p>The owner creates a profile for each dog, gives a few photos of it so the system can learn to recognize it, and
sets a schedule: up to four meals per dog per day, a portion in grams for each meal, and a <b>calling order</b>
(for example the shy dog first). At meal time the feeder serves the dogs one by one in that order.</p>
<p>When an animal comes in front of the bowl, the feeder takes a photo and asks the AI server who it is. If it is
the dog whose meal is running, the feeder dispenses one burst of kibble, checks again that the same dog is still
there, and repeats until the portion is complete or the dog leaves. Any other dog of the home is refused. A dog
that already had its meal is refused ("no seconds"). An unknown dog receives one small portion, at most once per
meal, and the owner is notified. A person, a cat or an empty scene receives nothing.</p>
<p>The feeder must keep working when the WiFi or the AI server is down. In that case it serves the meals in the
owner's order without recognition and keeps its logs until it can send them. It must never leave the motor
energized when it is not dispensing, and it must report every meal (dog, time, grams served, grams eaten).</p>""")
    a(section("Environment, Sensors and Actuators"))
    a(table("Inputs and outputs of the feeder", ["Device", "Kind", "Purpose", "Prototype status"], [
        ["HC-SR04 ultrasonic sensor", "Input", "Detect an animal closer than 25 cm", "Tested, in the demo"],
        ["OV2640 camera on the ESP32-CAM", "Input", "Photo of the animal for recognition", "Tested, in the demo"],
        ["5 kg load cell with HX711", "Input", "Grams served and eaten; jam detection", "Tested, calibrated (368 counts/g)"],
        ["VL53L0X time of flight sensor", "Input", "Food level in the tank", "Wired (circuit 8)"],
        ["DS3231 real-time clock", "Timer", "Meal times, also during a power cut", "Test program written"],
        ["Push button and blue user button", "Input", "New day (demo); pairing, reset (final)", "Blue button in the demo; button test written"],
        ["NEMA 17 stepper with DRV8825", "Output", "Turns the auger, one turn per burst", "Tested, in the demo"],
        ["MAX98357A amplifier and speaker", "Output", "Plays each dog's recorded call", "Wired (circuit 4)"],
        ["microSD card (SPI)", "Storage", "Voice clips, schedule copy, offline logs", "Wired (circuit 9)"],
        ["Status LEDs", "Output", "Watching, dispensing, blocked, error", "In the demo (LD1, LD2, LD3)"],
    ], widths=["28%", "11%", "36%", "25%"]))
    a(section("Scope of This Prototype"))
    a("""<p>Out of scope for the prototype are water level, live talk with the dog, video history and the final
plastic enclosure. Cats are left for a later version, because recognition, portions and food differ. The AI server
runs on a team laptop for the demonstration and is designed to move to a cloud host later.</p>""")

    # ------------------------------------------------------------ Chapter 3
    a(chapter("Requirements Modeling"))
    a("""<p>Requirements are captured in two complementary ways, as recommended in [2, ch. 13] and [1, ch. 6]:
a SysML requirements model that lists and traces the requirements, and a use case model that describes the
interactions between the actors and the system.</p>""")
    a(section("Requirements Diagram"))
    a("""<p>Figure 3.1 shows the top requirement and how it is decomposed (containment, the crossed circle) into four
functional requirements, and how three non-functional requirements are derived from them («deriveReqt»).</p>""")
    a(fig(F.requirements(), "SysML requirements diagram of the core feeding requirement."))
    a(section("Functional Requirements"))
    a(table("Functional requirements and their status", ["Id", "Requirement", "Status (17 Dec 2026)"], [
        ["F1", "Detect an animal closer than 25 cm that stays at least 0.3 s, and ignore a hand passing by", "Implemented and tested"],
        ["F2", "Photograph the animal and identify it as one of the home's dogs, an unknown dog, or no dog", "Implemented and tested (12 of 12 live)"],
        ["F3", "Serve the dog whose meal is running in bursts, re-checking it between bursts, up to its portion", "Implemented, full chain run"],
        ["F4", "Refuse another dog of the home during a meal, and refuse seconds after a dog's meal", "Implemented"],
        ["F5", "Give an unknown dog one small portion at most once per meal", "Implemented"],
        ["F6", "Serve the dogs in the owner's calling order", "Implemented (fixed order in the demo)"],
        ["F7", "Start a new feeding day (button in the demo, clock and schedule in the final design)", "Button implemented; clock designed"],
        ["F8", "Weigh food served and eaten; detect a jam after 3 bursts without weight gain", "Scale tested and calibrated; fill by weight written, not tested"],
        ["F9", "Play the dog's recorded call at meal time", "Designed and wired"],
        ["F10", "Keep the schedule and logs on the SD card and feed without WiFi", "Designed"],
        ["F11", "Report every meal and alert to the app through the server", "Server endpoints built; feeder side designed"],
        ["F12", "Suggest a feeding plan, write daily reports, answer owner questions (generative AI)", "Implemented in the AI server"],
        ["F13", "Stream the feeder state to a computer for monitoring (live 3D page)", "Implemented; tested in simulation, not yet with the board"],
    ], widths=["7%", "68%", "25%"]))
    a(section("Non-Functional Requirements"))
    a(table("Non-functional requirements, with the value measured or designed", ["Id", "Requirement", "Target", "Achieved"], [
        ["NF1", "Response time: confirmed presence to first auger step", "under 2 s", "about 1.0 s typical (Section 9.2)"],
        ["NF2", "Recognition: right dog accepted / wrong dog accepted", "≥ 90 % / ≤ 2 %", "91.3 % / 0.0 % on held-out dogs"],
        ["NF3", "Safe motor state: driver disabled outside a burst", "always", "EN high before the pins become outputs"],
        ["NF4", "Auger speed in the high torque range of the motor", "15 to 60 turns/min", "15 turns/min (800 steps/s)"],
        ["NF5", "Step timing stability", "jitter well below one step", "+0.69 ms once every 40 steps (Section 9.3)"],
        ["NF6", "Board link: readable text lines, each answered", "115200 baud, 8N1", "Implemented, OK after every DOG"],
        ["NF7", "Power from one adapter", "≤ 2 A at 12 V", "about 1.6 A peak"],
        ["NF8", "Prototype electronics cost", "≤ 500 TND", "about 418 TND (464 with tools)"],
        ["NF9", "Availability without WiFi", "feed in owner's order", "Designed; the demo refuses food instead (safe)"],
        ["NF10", "Maintainability: every tuning value is a named constant", "all", "Yes, at the top of main.c"],
    ], widths=["7%", "43%", "20%", "30%"]))
    a(section("Use Case Model"))
    a("""<p>As in the case studies of [1, sec. 19.3], the use case model combines a systems engineering view (the dog
and the owner are actors, not the devices they use) with a software view (the meal clock is an actor because it
starts the meals). The AI server and Firebase are external system actors. Figure 3.2 shows the model.</p>""")
    a(fig(F.usecases(), "Use case diagram of Kibbly. The dashed use case is designed but not implemented."))
    a(section("Use Case Descriptions"))
    a(sub("Serve Meal"))
    a(usecase_box([
        ("Use case", "Serve Meal"),
        ("Summary", "The dog whose meal is running comes to the bowl, and the feeder serves its portion in bursts."),
        ("Actors", "Dog (primary), AI Server (secondary), Meal Clock (secondary)"),
        ("Precondition", "The feeder is watching the bowl, the meal of the dog is running, food is in the hopper."),
        ("Main sequence", [
            "Dog comes closer than 25 cm to the bowl.",
            "System confirms the presence after 0.3 s and asks the camera for a photo (include Recognize Dog).",
            "AI Server identifies the dog as the meal's dog and answers serve.",
            "System dispenses one burst of 20 g (include Dispense Portion) and adds it to the grams served.",
            "System waits 1 s and checks that an animal is still at the bowl.",
            "System repeats steps 2 to 5 while the same dog stays and the portion is not complete.",
            "System marks the meal as done, waits until the bowl is clear and starts the meal of the next dog.",
        ]),
        ("Alternative sequences", [
            "Step 3: the animal is another dog of the home: Block Wrong Dog (extend).",
            "Step 3: the animal is an unknown dog: Feed Unknown Dog (extend).",
            "Step 3: no dog in the photo (person, cat, empty): nothing is served; watching again after 2 s.",
            "Step 3: the AI is unsure between two dogs (wait): new photo after 2 s, at most 3 tries.",
            "Step 3: no answer within 12 s: nothing is served, the red LED blinks (demo); Feed Offline in the final design (extend).",
            "Step 5: the dog left: the meal stays open and goes on at the next visit.",
        ]),
        ("Nonfunctional requirements", "NF1 response under 2 s; NF2 recognition accuracy; NF3 motor disabled between bursts."),
        ("Postcondition", "The dog received its portion, or the visit ended without food for another animal."),
    ]))
    a(sub("Recognize Dog (included)"))
    a(usecase_box([
        ("Summary", "The system identifies the animal in front of the bowl."),
        ("Actors", "AI Server (secondary)"),
        ("Main sequence", [
            "System sends PHOTO,&lt;meal dog&gt; to the ESP32-CAM, which answers OK at once.",
            "ESP32-CAM takes a 640 × 480 JPEG photo and sends it to the AI server (POST /recognize).",
            "AI Server finds the dog (YOLO11n, or a CLIP scene check), describes it (DINOv2 and a learned layer) and matches it against the enrolled dogs.",
            "AI Server applies the serving rule and answers the dog, the confidence and the action.",
            "ESP32-CAM forwards DOG,&lt;who&gt;,&lt;percent&gt;,&lt;action&gt; to the STM32, which answers OK.",
        ]),
        ("Postcondition", "The STM32 knows one of six actions: serve, block, unknown_portion, wait, nothing, error."),
    ]))
    a(sub("Dispense Portion (included)"))
    a(usecase_box([
        ("Summary", "The motor turns the auger by one burst."),
        ("Main sequence", [
            "System enables the driver (EN low) and sets the direction toward the outlet.",
            "System sends 3200 step pulses at 800 per second: one auger turn in 4 s.",
            "System disables the driver (EN high) so the motor stays cool and free.",
        ]),
        ("Alternative sequence", "Final design: after each burst the scale must have gained at least 2 g; after 3 bursts without gain the system stops and raises a jam alert."),
    ]))
    a(sub("Start New Day"))
    a(usecase_box([
        ("Summary", "All dogs may eat again; the meals restart in the calling order."),
        ("Actors", "Owner (demo: blue button B1), Meal Clock (final design: midnight on the DS3231)"),
        ("Main sequence", ["Owner presses the blue button.", "System resets the meal index, the grams served and the unknown dog portion, and announces the first meal."]),
    ]))
    a(sub("Set Up Dog Profile and Generate Feeding Plan"))
    a(usecase_box([
        ("Summary", "The owner adds a dog in the app and receives a suggested feeding plan."),
        ("Actors", "Owner (primary), AI Server (secondary), Firebase (secondary)"),
        ("Main sequence", [
            "Owner enters name, breed, age, weight and activity level.",
            "Owner adds photos of the dog; the server builds its recognition profile (at least 3 usable photos).",
            "AI Server computes the daily energy need and grams per meal in code, and a language model writes the explanation.",
            "Owner confirms or edits the plan, sets the calling order and records the dog's call.",
        ]),
    ]))
    return "".join(h)


def part1b():
    """Chapters 4 and 5."""
    h = []
    a = h.append
    a(chapter("Structural Modeling and Hardware Architecture"))
    a("""<p>Structural modeling defines the boundary of the system and its parts before any software is designed
[1, ch. 5]. We first model the problem domain, then the context of the whole system, then the hardware/software
boundary, and finally the hardware architecture in detail.</p>""")
    a(section("Conceptual Structural Model of the Problem Domain"))
    a("""<p>Figure 4.1 is a SysML block definition diagram of the real-world entities. The feeder is a composite block
with the stereotype «embedded system», composed of input devices, output devices, a timer, storage and the
mechanical parts.</p>""")
    a(fig(F.bdd_domain(), "Conceptual structural model of the problem domain (SysML block definition diagram)."))
    a(section("System Context"))
    a("""<p>The system context diagram (Figure 4.2) shows the feeder as one block and the external entities it
interacts with, with the multiplicities of the associations: one to four dogs per feeder, one or more owners,
one AI server, one database and one power source.</p>""")
    a(fig(F.context(), "System context diagram (SysML block definition diagram)."))
    a(section("Hardware/Software Boundary and Software Context"))
    a("""<p>Inside the feeder the software of the STM32 sees the world only through devices. Replacing the actors by
those devices gives the software context diagram of Figure 4.3 [1, sec. 5.6]. The ESP32-CAM is modeled as an
external system: for the STM32 it is a proxy that turns a PHOTO request into a recognition answer.</p>""")
    a(fig(F.sw_context(), "Software system context of the STM32 feeder control software."))
    a(section("System Overview"))
    a("""<p>Figure 4.4 summarizes the three layers of the system. The <b>STM32 is the brain</b>: it owns the meal
logic and the motor, and it is the only part that must keep working when everything else fails. The <b>ESP32-CAM
is the eyes and the internet link</b>: it only acts when the STM32 asks. The <b>AI server</b> perceives (who is
there) and decides the action with fixed rules in code; models never decide to dispense.</p>""")
    a(fig(F.overview(), "Three layer overview of the Kibbly system."))
    a(table("Who decides what", ["Decision or job", "STM32", "ESP32-CAM", "AI server"], [
        ["Detect an animal at the bowl", "Yes (ultrasonic)", "No", "No"],
        ["Take the photo", "Asks", "Yes", "No"],
        ["Identify the dog and choose the action", "No", "Forwards", "Yes, rule in code"],
        ["Turn the motor, count grams", "Yes", "No", "No"],
        ["Meal clock, calling order", "Yes", "No", "Stores the schedule"],
        ["Talk to the database", "No", "Yes (through the server)", "Yes"],
        ["Keep feeding without WiFi", "Yes (designed)", "No", "No"],
    ], widths=["40%", "20%", "20%", "20%"]))
    a(section("Internal Block Diagram of the Hardware"))
    a("""<p>Figure 4.5 is a SysML internal block diagram: each part of the feeder is shown with the STM32 peripheral
and the pins that connect it. Pins were chosen to avoid those used on the NUCLEO-144 board by Ethernet, USB and the
ST-LINK [3]. The full pin plan is in Appendix A.</p>""")
    a(fig(F.ibd(), "Internal block diagram of the feeder hardware with buses and pins."))
    a(table("Main components and why they were chosen", ["Component", "Interface", "Supply", "Reason for the choice"], [
        ["NUCLEO-F439ZI (STM32F439ZI, Cortex-M4F, up to 180 MHz, 2 MB flash)", "All", "5 V", "Enough timers, UARTs, I2C, SPI and I2S for every part; ST-LINK debugger on board; owned by the team"],
        ["ESP32-CAM (ESP32 with OV2640)", "UART, WiFi", "5 V", "Camera and WiFi in one cheap module sold locally; flashed through an ESP32 DevKit V1"],
        ["NEMA 17 17HS4401 + DRV8825 on a carrier", "STEP, DIR, EN", "12 V", "Precise, repeatable turns for portion control; 1/16 microstepping for smooth slow motion"],
        ["HC-SR04", "TRIG, ECHO (divider 1 kΩ / 2 kΩ)", "5 V", "Cheap, 2 cm to 4 m range; the 3.3 V versions are not sold locally"],
        ["5 kg bar load cell + HX711", "2 wire serial", "3.3 V", "Sub-gram resolution for 5 g bursts with a wide overload margin"],
        ["VL53L0X", "I2C 0x29", "3.3 V", "Tank level up to 2 m; ST driver available"],
        ["DS3231", "I2C 0x68", "3.3 V", "Accurate clock with a coin cell, survives power cuts"],
        ["MAX98357A + 3 W speaker", "I2S with DMA", "5 V", "Clean digital audio for the dog's recorded call"],
        ["microSD module", "SPI, FatFs", "5 V", "Voice clips, schedule copy and offline logs"],
        ["XL4015 buck converter", "", "12 V in, 5 V out, 5 A", "One adapter feeds everything; enough current for WiFi and audio peaks"],
    ], widths=["30%", "17%", "12%", "41%"], small=True))
    a(section("Communication Links"))
    a(table("Links between the parts", ["Link", "Type", "Setting"], [
        ["STM32 and ESP32-CAM", "UART text lines, 3.3 V", "USART6, 115200 baud, 8N1, lines end with \\n"],
        ["STM32 and computer", "UART through the ST-LINK", "USART3, 115200 baud: monitor lines for the 3D page"],
        ["STM32 and DRV8825", "STEP pulses, DIR and EN levels", "1/16 step, 3200 steps per turn, 800 steps/s"],
        ["STM32 and HC-SR04", "10 µs TRIG pulse, ECHO pulse width", "one reading every 70 ms, mm = µs × 10 / 58"],
        ["STM32 and HX711", "clock and data", "10 readings/s, gain 128"],
        ["STM32, VL53L0X and DS3231", "I2C1", "400 kHz"],
        ["STM32 and microSD", "SPI1 mode 0, FatFs", "about 350 kHz at start, then up to 11 MHz"],
        ["STM32 and MAX98357A", "I2S3 with DMA", "WAV 16 kHz, 16 bit, mono"],
        ["ESP32-CAM and AI server", "HTTP over WiFi, header X-Kibbly-Key", "JPEG 640 × 480, answer in about 1 s"],
    ], widths=["26%", "34%", "40%"]))
    a(section("Power Architecture"))
    a("""<p>One 12 V adapter powers the whole feeder (Figure 4.6). The 12 V goes from the DC jack straight to the motor
driver carrier and to an XL4015 buck converter set to 5.0 V; it never touches the breadboard. The 5 V rail feeds
the Nucleo, the ESP32-CAM (with a 470 µF capacitor next to it against WiFi current peaks), the amplifier and the
5 V sensors. The Nucleo's own regulator gives 3.3 V to the low power parts. All grounds are joined.</p>""")
    a(fig(F.power(), "Power distribution of the feeder."))
    a(fig(F.power_chart(), "Peak current of each load. Total from the adapter: about 1.6 A, so a 2 A adapter is enough and 3 A leaves margin.", width="85%"))
    a("""<p>Safety rules applied: the buck converter is set to 5.0 V with a multimeter before anything is connected (measured
5.0 V on the installed board); the Nucleo 5V wire to the rail was removed when the converter was installed, so two
5 V sources are never joined; the
motor wires are never plugged or unplugged while the driver is powered; the driver current is set with Vref
(I = 2 × Vref) to about 1 A.</p>""")
    a(section("Full Circuit"))
    a("""<p>Every part was drawn hole by hole on one 830 point breadboard, then checked by a script: 102 holes are used
and none twice. Figure 4.8 shows the result; the 20 signal wires to the Nucleo are drawn as tags so the picture
stays readable.</p>""")
    a(img(f"{K}/hardware/circuits_by_part/11_full_circuit/11_full_circuit.svg", "Full circuit of the feeder on one breadboard (circuit 11).", width="100%"))
    a(section("Bill of Materials and Cost"))
    a("""<p>Every electronic part of the prototype is owned by the team except the speaker (about 8 TND). The cost could
be reduced further by buying capacitors one by one instead of kits, and by flashing the ESP32-CAM with the DevKit the
team already has instead of buying a USB board, which is what we did.</p>""")
    a(fig(F.cost_chart(), "Cost of the prototype from scratch by group, in Tunisian dinars (shop prices of 9 November 2026). Total about 464 TND with tools.", width="85%"))

    # ------------------------------------------------------------ Chapter 5
    a(chapter("Mechanical Design of the Dispenser"))
    a(section("Choice of the Mechanism"))
    a("""<p>Two dispensing mechanisms were considered: a paddle wheel turned by a servo, and an auger (screw conveyor)
turned by a stepper motor. The auger was chosen because the quantity moved is proportional to the angle turned,
which a stepper controls exactly in open loop; because kibble cannot fall through by itself when the auger is
stopped; and because the same part works for small and large kibble.</p>""")
    a(section("Auger and Tube"))
    a(fig(F.portion_geom(), "Auger geometry and portion model."))
    a(table("Main dimensions of the auger and the tube", ["Part", "Dimension", "Value"], [
        ["Auger", "Length, turns", "300 mm, 6.5 turns"],
        ["Auger", "Outer diameter, core diameter, pitch, flight thickness", "50, 16, 40, 3 mm"],
        ["Auger", "Motor hole (D shape), set screw", "5.2 mm, flat 4.7 mm; M3 at 5 mm from the end"],
        ["Tube", "Inside diameter, wall", "54 mm (2 mm clearance), 3 mm"],
        ["Tube", "Hopper opening, outlet opening (from the motor end)", "25 to 105 mm, 228 to 285 mm"],
        ["Tube", "Motor plate, holes", "50.3 × 50.3 mm, M3 on 31 × 31 mm, 22.6 mm boss hole"],
        ["Whole dispenser", "Length with motor, height, width", "345, 165, 130 mm"],
    ], widths=["18%", "52%", "30%"]))
    a("""<p><b>Portion model.</b> One auger turn equals 3200 microsteps and moves one pitch of kibble toward the outlet.
The firmware assumes 20 g per turn; the 3D model estimated between 20 and 30 g depending on the kibble. The exact
value will be calibrated with the load cell, which is already calibrated itself (Section 10.5), using the fill by
weight test program that turns the auger until the bowl holds 300 g and reports the number of steps, and the burst size can then be reduced to the 5 g of the
specification by turning a fraction of a turn (800 steps for a quarter turn are already used for the unknown dog
portion).</p>""")
    a(table("Torque check of the 17HS4401 against the auger load", ["Condition", "Torque"], [
        ["Needed: 1 kg of kibble on the auger, friction 0.5, mean radius 16.5 mm", "about 0.09 N·m"],
        ["Available at Vref 0.40 V (0.8 A, as measured on 30 November)", "about 0.13 N·m (too tight)"],
        ["Available at Vref 0.50 V (1.0 A)", "about 0.16 N·m"],
        ["Available at Vref 0.60 V (1.2 A), recommended", "about 0.20 N·m (twice the need)"],
    ], widths=["72%", "28%"]))
    a("""<p>A stepper loses torque as it speeds up, so the auger turns slowly: 800 steps per second is 15 turns per
minute, at the low end of the 15 to 60 turns per minute range where the motor keeps most of its torque. Going
slower is not better: with the auger fitted, 400 steps per second made the motor buzz without turning, while 800
steps per second turned reliably (Section 10.2). The likely causes are a resonance of the motor at that speed and
the low current (Vref is still 0.40 V), which is why raising Vref is the first item of the future work.</p>""")
    a(img(f"{K}/hardware/3d_models/dispenser/dispenser_preview.png", "The dispenser cut open: hopper, tube, auger and outlet (Blender model).", width="82%"))
    a(section("Scale Under the Bowl"))
    a("""<p>The 5 kg bar load cell is mounted like a diving board: one end is screwed to a base on a spacer, the other end
carries the bowl plate on a second spacer, so the bar bends under the weight. A grub screw under the free end acts as
an overload stop when a dog leans on the bowl.</p>""")
    a(img(f"{K}/hardware/3d_models/scale/feeder_scale_under_dispenser.png", "The scale placed under the outlet of the dispenser.", width="78%"))
    a(section("3D Printing"))
    a(table("Printed parts (PETG, 0.2 mm layers, 4 walls, 30 % infill)", ["#", "Part", "Size (mm)", "Orientation", "Time"], [
        ["1", "Auger, motor half", "50 × 50 × 162", "Standing on the motor hub", "4 h"],
        ["2", "Auger, far half", "50 × 50 × 150", "Standing on the hex socket", "4 h"],
        ["3", "Tube, motor half with hopper and feet", "130 × 165 × 158", "On its two feet, 8 mm brim", "8 h"],
        ["4", "Tube, outlet half", "84 × 92 × 147", "Standing on the end cap", "5 h"],
        ["5 to 7", "Scale base, two spacers, plate", "up to 190 × 190 × 11", "Flat", "about 4.5 h"],
    ], widths=["8%", "36%", "20%", "26%", "10%"]))
    a("""<p>The first print of the tube motor half failed (loose "spaghetti" filament). It had been placed on its small
50 mm motor plate, so the hopper and the feet were printed in the air. An overhang analysis of the model compared
three orientations and led to printing it on its feet with tree supports everywhere:</p>""")
    a(table("Overhang analysis of the tube motor half", ["Orientation", "Bed contact", "Area needing support"], [
        ["On the motor plate (first try)", "21 cm²", "249 cm²"],
        ["On its two feet (chosen)", "29 cm²", "86 cm²"],
        ["On its side", "0 cm²", "378 cm²"],
    ], widths=["50%", "25%", "25%"]))
    return "".join(h)
