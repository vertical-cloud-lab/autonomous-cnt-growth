# Gas-ends outreach drafts (issue 84, 2026-12-16)

Drafts only. Nothing here has been sent; Sterling reviews and sends.

| File | To (role) | BOM lines | What the answer settles |
|---|---|---|---|
| [`witt-85-10-flashback-arrestor.txt`](witt-85-10-flashback-arrestor.txt) | WITT Gas Controls (US) sales and technical support | growth GE05 | Whether 143-149 suits the exhaust side, its pressure drop at 1 to 50 slpm (`params.yaml` `arrestor_dp_kPa_per_slpm_air` is read from a chart), price, lead time, US distributor, STEP |
| [`generant-vrvi-relief-valves.txt`](generant-vrvi-relief-valves.txt) | Generant technical sales | growth GE10 | The full code for the 0.5 psig in-line valve, its flow near set (the two-valve choice rests on one rated point), reverse sealing while the tube cools, price |
| [`dwyer-pressure-switch-hydrogen.txt`](dwyer-pressure-switch-hydrogen.txt) | Dwyer Omega technical support | growth GE18 (PS-1) | A 4.5 kPa switch listed for hydrogen (Group B), or the 1950 as simple apparatus behind a barrier (RISK-375) |
| [`vaisala-dmt153-flammable-gas.txt`](vaisala-dmt153-flammable-gas.txt) | Vaisala application support | growth G44 | Whether the DMT153 reads correctly in hydrogen and ethylene, how to install a non-Ex transmitter on flammable process gas, live pressure input, accuracy at -62 to -31 C frost point (RISK-375) |
| [`mti-quartz-tube-flow.txt`](mti-quartz-tube-flow.txt) | MTI technical support | option C's tube (GC series) | Whether MTI's "<200 SCCM" thermal-shock caution applies at 1,000 to 1,700 sccm with preheating, what sets the 3 psig limit, spare tube price (RISK-376) |
| [`byu-ehs-gas-ends.txt`](byu-ehs-gas-ends.txt) | BYU Risk Management and Safety (follow-up to [`../byu-ehs-safety-prereview.txt`](../byu-ehs-safety-prereview.txt)) | all GE and GW lines | Dilution without burn-off, the three points from the failure-modes check, and whether the enclosure is an unclassified location |

## Notes for Sterling (not part of the messages)

- **MTI:** [`../vendors/11-mti.txt`](../vendors/11-mti.txt) asks about systems and quotes, not the
  flow caution. If both go, merge them into one message.
- **Group B:** hydrogen is Class I Group B and ethylene Group C. The Dwyer 1950 is listed for
  Groups C and D, so it is fine for ethylene alone but not for hydrogen. If EHS says the ventilated
  enclosure is unclassified, the 1950 may do; the Dwyer message still asks about wetted parts.
- **Dates:** the reply dates match the other drafts (December 22, January 8).
