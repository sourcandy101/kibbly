# Final project report

The final project report of Kibbly for ECE-355 Real Time Embedded Systems, written by Youssef Bousnina.

| File | Content |
|---|---|
| [kibbly_final_report.pdf](kibbly_final_report.pdf) | The report: 58 pages, 31 figures, 36 tables |
| [source/](source/) | The Python program that builds the report, with every diagram and chart drawn in SVG |

## Content

1. Introduction, problem description and requirements (SysML requirements and use cases).
2. Structural modeling and hardware architecture: block diagrams, internal blocks, power, bill of materials and cost.
3. Mechanical design of the dispenser.
4. Analysis and design modeling with COMET/RTE: state machines, sequence diagrams, tasks and their priorities.
5. Performance analysis: event sequence, step jitter, blocking and rate monotonic analysis.
6. Testing and results up to 17 December 2026, from [hardware/03_component_tests](../../hardware/03_component_tests/) and [hardware/06_integration](../../hardware/06_integration/README.md).
7. Discussion, conclusion and future work, references and appendices.

The cover still has placeholders for the university name, its logo and the professor's name.

## Building it again

On a Mac with Google Chrome installed:

```
cd docs/final_report/source
python3 build.py
```

It writes `kibbly_final_report.pdf` one folder up. The program reads the circuit pictures and 3D previews from the repository, so run it from inside the repository. Temporary files (`report.html`, `pass1.pdf`) stay in `source/` and are ignored by git.
