# Introduction
Robot description packages for the bipedal humanoid robots developed by RoboNex.

## Packages

### Robot descriptions

Every robot model lives under [`robots/`](robots).

| Robot | Package / model | DOF |
| :--- | :--- | ---: |
| RoboNex Ver.1 | [`ver1_description`](robots/ver1_description) | 12 |
| RoboNex Ver.2 | [`ver2_description`](robots/ver2_description) | 12 + 1 |
| RoboNex Ver.3 | [`ver3_description`](robots/ver3_description) | 12 + 10 + 2 |

`DOF` counts the actuated joints as legs + arms + neck. Ver.2 holds its neck at 0 in MuJoCo and Isaac; the Ver.3 `legs` variant holds the arms and neck at 0.

# License
Licensed under [CC BY-NC-SA 4.0](LICENSE). Copyright 2026 RoboNex. See [NOTICE](NOTICE).
