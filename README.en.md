# Standard Stock Search Skill

[中文](README.md) | English

Search public stock sources using a brand, full part number, quantity and delivery destination. Organize prices, stock information, sources and items requiring confirmation in a three-sheet Excel report.

[Watch the 76-second demo](docs/promotion/assets/demo.mp4) · [Example report](docs/promotion/example/现货搜索报告-试跑.xlsx) · [Quick start in Chinese](docs/promotion/quick-start.md)

[![Demo cover in Chinese](docs/promotion/assets/cover.png)](docs/promotion/assets/demo.mp4)

## Recorded trial

The current downloadable example covers OMRON E2E-X2D1-N 2M, 20 units, Shenzhen, China. The bounded public search on November 29, 2026 records checks or access barriers for ten named channels, eight product leads, and zero fully confirmed offers. Cached quantities are historical observations, not live availability.

The 76-second video and cover show the earlier WorkBuddy E2E-X5ME1-Z case; they are historical workflow demonstrations, not a recording of this new report. See the [case notes](docs/promotion/case-study.md).

## Outputs and requirements

- Demand summary: part number, quantity, destination and purchase conditions.
- Channel quotation details: matching status, units, currencies, stock, sources and unresolved items.
- Search notes: coverage, comparison rules and access limits.

Search starts in mainland China and expands globally under the skill's rules. One product can be entered in chat; multiple products use the Excel template. The skill does not automatically log in, contact sellers or place orders.

Download the repository ZIP, extract it and keep the complete inner `standard-stock-search/` directory, including SKILL.md, references, scripts and assets. Follow the [English user guide](docs/en/user-guide.md) and [platform requirements](standard-stock-search/references/en/platforms.md). The Agent must support web research, file reading and Excel creation. Dependencies are not bundled.

## Verification status

The existing repository records release v0.1.12 and local Codex testing. The new WorkBuddy evidence is a single user-provided recording and workbook; the client version, installation sequence and separate-computer validation are not documented. Instructions for other clients are not proof of successful end-to-end testing.

Chinese and English documentation share the same code. Excel labels, command messages and enum values remain Chinese. This draft updates instructions and shared report validation. Nineteen logic tests and five portable-backend tests passed. Old task JSON requires real evidence enrichment. Quote source market is independent of checklist membership and currency; unresolved markets cannot qualify.

<sub>Feedback and license</sub>

Record the client and OS versions, skill version, setup issues, first-task outcome and actual repeat usage. Use the [feedback questions](docs/promotion/feedback.md) and remove sensitive information before posting publicly.

<sub>Copyright (c) 2026 Zhou Jie. Source-available under a custom license. Free for noncommercial use; all other use requires prior written authorization. Agent subscriptions and third-party costs are separate. This is not presented as a standard open-source license.</sub>

<sub>See [LICENSE](LICENSE), the [English translation](LICENSE.en.md), and [commercial licensing](standard-stock-search/COMMERCIAL-LICENSE.en.md). Contact: 3504264104@qq.com.</sub>

## v0.1.13 pre-run updates

The required channel name is 京东工品汇 (JD Gongpinhui). Before each invocation, ensure_latest.py checks the latest official stable release and installs newer files with integrity checks and backups. Failures stop execution. Reread rules after updating. Legacy installations first need a complete package containing the updater. See [update mechanism](standard-stock-search/references/en/updates.md).
