# EDA Findings

## Five-number summary

| column | minimum | Q1 | median | Q3 | maximum |
|---|---:|---:|---:|---:|---:|
| order_value_inr | 95.0000 | 244.7500 | 312.0000 | 430.0000 | 8874.0000 |
| delivery_distance_km | 0.4000 | 2.4000 | 3.7000 | 5.4000 | 14.0000 |
| actual_delivery_min | 13.0000 | 39.0000 | 49.0000 | 59.0000 | 290.0000 |
| restaurant_rating | 2.5000 | 3.7000 | 4.1000 | 4.4000 | 5.0000 |

## IQR outliers

| column | lower fence | upper fence | outlier count |
|---|---:|---:|---:|
| order_value_inr | -33.1250 | 707.8750 | 421 |
| delivery_distance_km | -2.1000 | 9.9000 | 106 |
| actual_delivery_min | 9.0000 | 89.0000 | 108 |
| restaurant_rating | 2.6500 | 5.4500 | 13 |

## Numeric correlations with refund_requested

| numeric column | correlation | absolute correlation |
|---|---:|---:|
| actual_delivery_min | 0.334324 | 0.334324 |
| restaurant_rating | -0.120365 | 0.120365 |
| order_hour | 0.076916 | 0.076916 |
| items_count | 0.051157 | 0.051157 |
| orders_last_90d | -0.033670 | 0.033670 |
| avg_order_value_inr | 0.033371 | 0.033371 |
| delivery_distance_km | 0.019707 | 0.019707 |
| promised_eta_min | 0.017014 | 0.017014 |
| customer_tenure_days | -0.015389 | 0.015389 |
| customer_age | -0.006183 | 0.006183 |
| order_value_inr | 0.000405 | 0.000405 |

## Refund rate by category

| grouping | category | refund rate percent | count |
|---|---|---:|---:|
| city_tier | Metro | 10.0555 | 3242 |
| city_tier | Tier-2 | 13.1265 | 838 |
| payment_mode | Card | 10.9499 | 758 |
| payment_mode | Cash on Delivery | 12.0690 | 696 |
| payment_mode | UPI | 10.0091 | 2208 |
| payment_mode | Wallet | 11.4833 | 418 |
| weather | Clear | 9.7908 | 3299 |
| weather | Rain | 14.4686 | 781 |