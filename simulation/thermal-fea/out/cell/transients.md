# Transients (simulation, coarse mesh)

| Heat-up to 950 C at 100 C/min, H2/Ar 60/40 | dt 20 s | dt 10 s |
|---|---|---|
| heater_power_peak_W | 143.9 | 143.8 |
| heater_power_peak_t_s | 540 | 540 |
| substrate_within_5C_of_steady_t_s | 600 | 600 |
| substrate_rate_max_C_per_min | 92.1 | 92.3 |
| glass_center_vac_rate_max_C_per_min | 8 | 8.1 |
| glass_minutes_above_3C_per_min | 8 | 8 |
| glass_dT_peak_K | 50.6 | 44 |
| glass_through_thickness_peak_K | 3.3 | 3.1 |
| glass_max_end_C | 83 | 70.4 |
| peek_end_C | 79.1 | 50.9 |
| flange_end_C | 40.7 | 27.2 |

| Cool-down from 950 C, heater off, Ar | dt 30 s | dt 15 s (to 600 s) |
|---|---|---|
| t_end_s | 1800 | 600 |
| dt_s | 30 | 15 |
| substrate_start_C | 611.9 | 602.8 |
| substrate_end_C | 77.8 | 190.9 |
| glass_center_vac_cooling_rate_max_C_per_min | 7.55 | 7.8 |
| glass_minutes_cooling_faster_than_3C_per_min | 7 | 7 |
| peek_max_C | 111.4 | 111.6 |
| peek_end_C | 61.3 | 90.8 |
| substrate_below_600C_t_s | 120 | 120 |
| substrate_below_400C_t_s | 240 | 240 |
| substrate_below_300C_t_s | 360 | 360 |
| substrate_below_200C_t_s | 600 | 600 |
| substrate_below_150C_t_s | 900 | not reached in the run |
| substrate_below_100C_t_s | 1440 | not reached in the run |

Time-step check (largest difference at common output times):

- dt_check_heatup, substrate.center: 0.6 at t = 600 s (fine-step value 777.1)
- dt_check_heatup, glass.center_vac: 0.3 at t = 540 s (fine-step value 51.3)
- dt_check_heatup, glass.dT_max_min: 0.2 at t = 660 s (fine-step value 40.2)
- dt_check_heatup, seals.connector_peek: 0.2 at t = 480 s (fine-step value 34.3)
- dt_check_heatup, energy_W.heater: 0.71 at t = 600 s (fine-step value 129.42)
- dt_check_cooldown, substrate.center: 10.9 at t = 120 s (fine-step value 488.2)
- dt_check_cooldown, glass.center_vac: 0.6 at t = 300 s (fine-step value 57.0)
- dt_check_cooldown, glass.dT_max_min: 0.5 at t = 300 s (fine-step value 14.3)
- dt_check_cooldown, seals.connector_peek: 0.2 at t = 240 s (fine-step value 106.4)
