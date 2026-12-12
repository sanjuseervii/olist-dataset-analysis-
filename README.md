# Olist Delivery Performance Analysis

**Question:** How often do late deliveries happen at Olist, what do they cost in customer satisfaction, and where in the delivery chain do they come from?

**Tools:** SQL (SQLite), Python (pandas), Power BI

![Dashboard](images/dashboard.png)

## Summary of findings

- About **5.8%** of delivered orders (5,561 of ~96K) arrived late.
- Late orders average a **2.27** review score versus **4.29** for on-time orders, a gap of roughly 2 stars.
- Late orders are concentrated in time. Orders placed in **Nov 2017, Feb 2018 and Mar 2018** had a late rate of about **13%**, against about **3%** in the baseline period (Jan to Oct 2017). Those three months hold roughly half of all late orders.
- The delay comes from **carrier transit, not sellers**. Seller handover stayed at a median of 2 days in every period, while carrier transit rose from a median of 7 to 9 days and the 90th percentile from 15 to 25 days in the peak months.
- Estimated delivery windows did not change (median about 22 to 23 days), so the problem is slower delivery, not tighter promises.
- Late rates rose in every state during the peak months, but some states were hit much harder (MA, CE, RJ, PA).

## Recommendations

1. Plan carrier capacity ahead of known peak periods, such as Black Friday and the weeks that follow.
2. Prioritise Rio de Janeiro (RJ): high late rate and high order volume together.
3. Monitor carriers on the north-east routes, where late rates were highest, and consider longer delivery estimates there during peak months.

## Data

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Kaggle), about 100K orders from 2016 to 2018. The raw data is not included in this repository. Tables used: orders, order_items, order_reviews, customers.

## Method

1. **Scope:** delivered orders with a delivery date only. Months with very few orders (late 2016, Sep to Oct 2018) were excluded from trends.
2. **Definition of late:** delivered 2 or more days after the estimated date. A 1-day difference was treated as on time to allow for timestamp noise.
3. **Delay buckets:** very early, early, on time, late, very late.
4. **Reviews:** one review per order (the latest), to avoid duplicated rows when joining.
5. **Time grouping:** trends use the **purchase month**, not the delivery month. Grouping by delivery month made orders bought in Feb to Mar 2018 show up as an April spike.
6. **Delivery stages:** purchase to carrier handover (seller days) and carrier handover to customer (carrier days).
7. **Periods:** baseline (Jan to Oct 2017), peak (Nov 2017, Feb 2018, Mar 2018) and elevated (the other months up to Aug 2018).

## What I tested and ruled out

- **An April 2018 spike.** It appeared in a delivery-month chart but disappeared when grouped by purchase month. It was caused by late orders bought in Feb to Mar.
- **The May 2018 truckers' strike as the main cause.** The late rate for orders bought in May 2018 was only about 5%, so it does not explain the peaks.
- **Seller delays.** Seller handover time was flat across all periods.

## Limitations

- The data covers 2016 to 2018 and may not reflect current operations.
- There is no cost or profit data, so the financial impact cannot be measured.
- The review score and lateness are associated, but this analysis does not prove lateness causes the lower score.
- Review comments are mostly missing, so reasons for low scores cannot be confirmed from text.
- Peak-month explanations such as Black Friday are hypotheses and have not been tested here.

## Repository structure

```
olist-delivery-analysis/
├── README.md
├── deliveryanalysis.py
├── dquery.sql
├── dashboard/
│   └── olist_dashboard.pbix
├── images/
└── requirements.txt
```

## Author

Sanju Devi S. | [GitHub](https://github.com/sanjuseervii) | [LinkedIn](https://www.linkedin.com/in/sanju-devi-s/)
