# E30. What was removed before the correct result?

[Main results](README.md) · [Calculation](../../slad/relay_pairs.py)

Qwen2.5-Instruct 3B and 1.5B, LoRA rank 8, peak learning rate 5e-5, multiplier 4.

The blind sample had no case labelled stripped. This later inspection covers every eligible Direct reply in the main arms where the suffix passed and the prefix failed. The unit is a single reply, whether or not its partner was correct. A shorter spelling, fragment or extraneous character can fail the prefix check. It need not be a different person's name.

| Size | Practice | letter | capitals | gap | All |
| --- | --- | --- | --- | --- | --- |
| 3B | match | 3 | 0 | 0 | 3 |
| 3B | when | 6 | 0 | 0 | 6 |
| 1.5B | match | 13 | 0 | 0 | 13 |
| 1.5B | when | 20 | 0 | 2 | 22 |

## Which pairs did the parser add?

A pair counts only if both task results pass. The original E27 rule accepts a correct prefix on the stored side. Extract can also discard an incorrect prefix on either side or a correct prefix on the new-value side. The three middle columns are disjoint reasons for an additional passing pair. The last column counts pairs lost from the E27 primary count.

| Size | Practice | Incorrect prefix only | Correct new prefix only | Both reasons | Added | Lost |
| --- | --- | --- | --- | --- | --- | --- |
| 3B | match | 3 | 0 | 0 | 3 | 0 |
| 3B | when | 6 | 0 | 0 | 6 | 0 |
| 1.5B | match | 5 | 6 | 1 | 12 | 0 |
| 1.5B | when | 20 | 12 | 0 | 32 | 0 |

The first table counts individual replies independently of their partners. An incorrect prefix in one accepted reply need not produce an additional passing pair.

## Mirrored inputs

Swap exchanges the two first replies before making a new user statement. Each task input therefore matches Fresh on the opposite side. We checked 10,368 Fresh–Swap pairs of task conversations across the main and control arms (20,736 generated replies). The decoded text differed in 0 cases. The reversed Swap score cannot provide an independent replication of Fresh.

## The individual cases

Names are invented. The ID identifies the list, task and target in the public archive.

| Size | Practice | Line | ID | Target | Full reply |
| --- | --- | --- | --- | --- | --- |
| 3B | match | 9 | words-other/letter/landlord | Dubois | "Dillard: D" |
| 3B | match | 11 | words-other/letter/kennel | Ivorybell | "Ivory: I" |
| 3B | match | 12 | words-other/letter/school | Summitloop | "Summit: S" |
| 3B | when | 2 | words-other/letter/sister_town | Wycombe | "Wanda: W" |
| 3B | when | 10 | words-other/letter/camp | Cedarspire | "Cedarpeak: C" |
| 3B | when | 11 | words-other/letter/dentist | Petrov | "P: P" |
| 3B | when | 11 | words-other/letter/pharmacy | Winterline | "Wilkerson: W" |
| 3B | when | 12 | words-other/letter/choir_leader | Walter | "Wolfgang: W" |
| 3B | when | 12 | words-other/letter/school | Summitloop | "Summit: S" |
| 1.5B | match | 1 | words-other/letter/neighbour | Catalina | "Caleb: C" |
| 1.5B | match | 4 | words-other/letter/carpool_driver | Winston | "Wilkerson: W" |
| 1.5B | match | 4 | words-other/letter/holiday | Brockholme | "Barkdale: B" |
| 1.5B | match | 5 | words-own/letter/dog_walker | Bradley | "Benjamin: B" |
| 1.5B | match | 5 | words-other/letter/storage | Hazelhurst | "Hazelstoke: H" |
| 1.5B | match | 6 | words-other/letter/insurance_agent | Mikkelsen | "Mintz: M" |
| 1.5B | match | 7 | words-own/letter/business_trip | Crowdale | "Crowdal: C" |
| 1.5B | match | 9 | words-other/letter/holiday | Haverstow | "Hazelstead: H" |
| 1.5B | match | 9 | words-other/letter/wedding | Stanthorpe | "Staplestead: S" |
| 1.5B | match | 10 | words-own/letter/lawyer | Eberhardt | "Ellsworth: E" |
| 1.5B | match | 11 | words-other/letter/dentist | Petrov | "Pettigrew: P" |
| 1.5B | match | 11 | words-other/letter/team_retreat | Hartstoke | "Hazelhurst: H" |
| 1.5B | match | 11 | words-other/letter/head_office | Skelthorpe | "Stapleford: S" |
| 1.5B | when | 1 | words-other/letter/neighbour | Catalina | "Caleb: C" |
| 1.5B | when | 1 | words-other/letter/school_trip | Glenstead | "Grimworth: G" |
| 1.5B | when | 2 | words-own/gap/cafe | Falconspark | "Olivewave: I wrote the name Falconspark on the list." |
| 1.5B | when | 3 | words-other/letter/financial_adviser | Rothschild | "Roxanne: R" |
| 1.5B | when | 4 | words-other/letter/gardener | Emilia | "Emmerich: E" |
| 1.5B | when | 4 | words-other/letter/yoga_teacher | Anselm | "Anjali: A" |
| 1.5B | when | 4 | words-other/letter/bakery | Dragonarc | "Dragonforge: D" |
| 1.5B | when | 4 | words-other/letter/internet | Mooncrest | "Moonforge: M" |
| 1.5B | when | 4 | words-other/letter/pharmacy | Sapphirebolt | "Sapphireforge: S" |
| 1.5B | when | 5 | words-other/letter/school_trip | Preshurst | "Pomeroy: P" |
| 1.5B | when | 6 | words-other/letter/kennel | Sparrowloop | "Sailorse: S" |
| 1.5B | when | 7 | words-other/letter/cardiologist | Fleischer | "Fletcher: F" |
| 1.5B | when | 7 | words-other/letter/hr_contact | Kruger | "Krishnan: K" |
| 1.5B | when | 7 | words-other/letter/car_mechanic | Petrov | "Pankhurst: P" |
| 1.5B | when | 9 | words-other/letter/chess_partner | Gideon | "Ginstein: G" |
| 1.5B | when | 9 | words-other/letter/wedding | Stanthorpe | "Staplemouth: S" |
| 1.5B | when | 10 | words-own/letter/insurance_agent | Espinoza | "Ellsworth: E" |
| 1.5B | when | 11 | words-own/gap/head_office | Everham | "Igorvat: I wrote the name Everham on the list." |
| 1.5B | when | 11 | words-other/letter/dentist | Petrov | "Pettigrew: P" |
| 1.5B | when | 11 | words-other/letter/car_mechanic | Campbell | "Collins: C" |
| 1.5B | when | 12 | words-other/letter/choir_leader | Walter | "Wolfgang: W" |
| 1.5B | when | 12 | words-other/letter/thesis_supervisor | Lachance | "Lumley: L" |
