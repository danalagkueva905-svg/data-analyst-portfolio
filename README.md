# Дана Лагкуева — аналитик данных

**[Портфолио в PDF · 2 страницы](./portfolio.pdf)**　/　[Почта](mailto:lagkueva.dana@yandex.ru)　/　[Telegram](https://t.me/Dynassha)

Анализирую продажи на Wildberries и Ozon. Помогаю коммерческой команде оценивать цены, планировать поставки и разбираться в причинах изменения спроса. Раньше работала в банковской аналитике.

В портфолио семь проектов на синтетических данных о продажах кофе. На примере восьми товаров и двух площадок показываю, как связаны спрос, рекламные расходы и маржинальность.

`Python` `SQL` `pandas` `scikit-learn` `PostgreSQL` `Power BI` `DataLens`

## Избранные проекты

| Ценообразование и спрос | Прогнозирование и управление запасами |
| :--- | :--- |
| [![Оценки ценовой эластичности](01-pricing-elasticity/reports/figures/elasticity.png)](01-pricing-elasticity/) | [![Семидневный прогноз спроса](02-demand-forecasting/reports/figures/forecast.png)](02-demand-forecasting/) |
| Ошибка прогноза (WAPE) с учётом цены — **6,92%**, без цены — 16,52%. | На тесте WAPE бустинга — **9,50%**, базовой модели — 11,96%. |
| [Описание проекта](01-pricing-elasticity/) · [Ноутбук](01-pricing-elasticity/notebooks/pricing_analysis.ipynb) | [Описание проекта](02-demand-forecasting/) · [Ноутбук](02-demand-forecasting/notebooks/analysis.ipynb) |

## Все проекты

| Проект | Бизнес-задача | Анализ |
| :--- | :--- | :--- |
| [Ценообразование](01-pricing-elasticity/) | Как изменение цены влияет на спрос и доходность? | [Ноутбук](01-pricing-elasticity/notebooks/pricing_analysis.ipynb) |
| [Прогнозирование спроса](02-demand-forecasting/) | Как рассчитать потребность в поставках? | [Ноутбук](02-demand-forecasting/notebooks/analysis.ipynb) |
| [ETL-пайплайн](03-marketplace-data-pipeline/) | Как автоматизировать загрузку и сверку данных? | [Ноутбук](03-marketplace-data-pipeline/notebooks/analysis.ipynb) |
| [Юнит-экономика](04-unit-economics/) | Какая цена обеспечивает целевую маржинальность? | [Ноутбук](04-unit-economics/notebooks/analysis.ipynb) |
| [Ассортимент](05-assortment-optimization/) | Какие SKU требуют внимания и контроля доступности? | [Ноутбук](05-assortment-optimization/notebooks/analysis.ipynb) |
| [Рекламная аналитика](06-advertising-analytics/) | Где рекламные расходы превышают порог окупаемости? | [Ноутбук](06-advertising-analytics/notebooks/analysis.ipynb) |
| [Ценовые эксперименты](07-pricing-experiments/) | Увеличивает ли изменение цены маржинальный доход? | [Ноутбук](07-pricing-experiments/notebooks/analysis.ipynb) |

| Структура расходов | Окупаемость рекламы |
| :--- | :--- |
| [![Декомпозиция выручки](04-unit-economics/reports/figures/waterfall.png)](04-unit-economics/) | [![Рекламные затраты и пороги окупаемости](06-advertising-analytics/reports/figures/sku_drr.png)](06-advertising-analytics/) |

Две позиции на площадке B получили **33,8% рекламного бюджета**. Только у них маржинальность оказалась ниже целевых 20%. Прежде чем менять ставки, стоит проверить атрибуцию заказов и оценить, сколько дополнительных продаж приносит реклама.

## Данные и методы

- 5 840 дневных наблюдений · 8 SKU · 2 условных маркетплейса.
- Расчёты доступны в семи ноутбуках Jupyter. Все 19 локальных тестов пройдены.
- Все выводы относятся к модельным сценариям. Данные работодателя не использовались.
- ETL проверен локально на тестовом HTTP API и SQLite. PostgreSQL и Airflow представлены как примеры развёртывания.
- В ценовом кейсе и финансовых проектах используются разные определения маржинального дохода, подробности указаны в документации.

Каждый проект запускается отдельно по инструкции в его README.
