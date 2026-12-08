# SB EnergyのAIインフラ投資仮説（2026-08-16）

観測時刻：2026-08-16T09:28:30+09:00｜[証拠データ](../../research/data/sb_energy_ai_infrastructure_evidence_2026-08-16.json)

## 投資判断への変更

**SB Energyは、ソフトバンクグループ（SBG）のAI投資を支える電力・データセンター基盤として評価する。SBGの純資産価値（NAV）への金額加算は保留する。** 2026年8月16日時点で、事業の方向は公式発表から読めるが、金額を決めるIPO条件と持分はそろっていない。

| 評価材料 | 2026年8月16日時点の判断 |
| --- | --- |
| NVIDIAの資本参加 | [ReutersがThe Informationを引用し、2026-08-15に最大30億ドルの出資協議を報道](https://www.reuters.com/business/nvidia-talks-invest-3-billion-sb-energy-part-openai-data-center-deal-information-2026-08-15/)。協議は `OBSERVED`。出資成立を前提にせず、SBGの価値押し上げは成立を条件とする `INFERRED`。 |
| SB EnergyのIPO評価額 | [Reutersが2026-05-26に500億ドル超を目指す可能性を報道](https://www.reuters.com/world/softbank-hires-banks-us-ipos-sb-energy-ai-robotics-spinoff-roze-sources-say-2026-05-26/)（`OBSERVED`）。発行体の開示・規制当局への提出資料による評価額は `UNVERIFIED`。同記事の約1000億ドルは別事業のRozeであり、旧仮説の「SB Energy 500億〜1000億ドル」は取り下げる。 |
| IPO後のSBG持分 | 約83%は `UNVERIFIED`。現時点の完全希薄化後持分とIPO後の持分を裏付ける一次資料がなく、83%をSBGの持分価値の計算から外す。 |

## 事業の方向を示す一次資料

[SB Energy](https://sbenergy.com/openai-and-softbank-group-partner-with-sb-energy/)と[OpenAI](https://openai.com/index/stargate-sb-energy-partnership/)は2026-01-09に、SBGとOpenAIがそれぞれ5億ドル、合計10億ドルをSB Energyに投資し、OpenAIがMilam Countyの初期データセンターで1.2 GWをリースすると発表した。同拠点はSB Energyが建設・運営し、同社は複数の数GW級拠点を開発中。Aresは2025年に8億ドルの償還可能優先株式に投資した。以上は `VERIFIED`。

[SB Energy自身の事業説明](https://sbenergy.com/who-we-are/)も、AIに必要なインフラを開発・建設・保有する方針を示す。電力、土地、データセンター開発・建設・保有を束ね、SBGのAI事業を物理面から支えるという位置づけは `INFERRED`。

```text
Arm
  = compute IP layer

OpenAI investment / Stargate relationship
  = model + AI demand layer

SB Energy
  = power + data-center development / ownership layer
```

## 判断を更新する条件

NVIDIAまたはSB Energyが資本参加を正式発表する、SB Energyが公開の登録届出書・目論見書でIPO条件と株主構成を示す、またはSBGが持分・投資簿価・公正価値を開示したときに見直す。NAVの金額算定にはIPO時の株式価値、SBGの完全希薄化後持分、SB Energyの純有利子負債・優先株式・IPO調達資金の使途をそろえる。持分の再計算では株式数、売出し、新株発行、転換条件を確認する。
