# Data Audit

## Raw orders audit

The raw orders file has 4080 rows and 21 columns, 80 fully duplicated rows, and 1048 distinct customers after deduplication. Missing counts:

| column | missing |
|---|---:|
| order_id | 0 |
| customer_id | 0 |
| order_date | 0 |
| order_hour | 0 |
| city | 0 |
| city_tier | 0 |
| cuisine_category | 0 |
| membership_level | 0 |
| payment_mode | 0 |
| weather | 0 |
| items_count | 0 |
| order_value_inr | 0 |
| delivery_distance_km | 0 |
| promised_eta_min | 0 |
| actual_delivery_min | 0 |
| restaurant_rating | 169 |
| customer_age | 195 |
| customer_tenure_days | 0 |
| orders_last_90d | 0 |
| avg_order_value_inr | 0 |
| refund_requested | 0 |

## Cleaning choices

Restaurant rating is median-imputed because rating is ordinal and the median is less sensitive to extreme values than the mean. Customer age is median-imputed for the same robust central-tendency reason. Order value outliers are retained and flagged using the 1.5 IQR rule; deleting them would discard legitimate high-value orders and materially weaken refund-risk learning. The cleaned table has 4000 rows, no missing values, and unique order IDs.

The distance bands use edges 0-2, 2-5, 5-8, and 8+ km, with the first and last bands open on the other side to cover the full range. Membership uses Basic=0, Silver=1, Gold=2 because ordinal category order matters. Alphabetical encoding would incorrectly make Basic < Gold < Silver or imply an unrelated alphabetic hierarchy.

Scaling is not performed in `build_features`; it is performed inside Part B on the training split only. Cleaning and segmentation use all rows as a documented simplification. This is a known simplification and is not a test-truth leak for model features, although segmentation statistics were intentionally computed on all customers.
