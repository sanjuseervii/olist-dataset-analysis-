import sqlite3
import pandas as pd 
import matplotlib.pyplot as plt
import numpy as np 
conn=sqlite3.connect('olist.sqlite')
orders = pd.read_sql("SELECT * FROM orders WHERE order_status='delivered'", conn)
reviews = pd.read_sql("SELECT * FROM order_reviews", conn)
print("tables loaded successfully")
print(orders.info())
print(reviews.info())
for c in ["order_delivered_customer_date", "order_estimated_delivery_date"]:
    orders[c] = pd.to_datetime(orders[c], errors="coerce")
orders=orders.dropna(subset=["order_delivered_customer_date", "order_estimated_delivery_date"])
orders['delay_days']=(orders['order_delivered_customer_date'].dt.normalize() - orders['order_estimated_delivery_date'].dt.normalize()).dt.days
# keeping the last review by an order 
reviews=reviews.sort_values('review_creation_date').drop_duplicates(subset=['order_id'], keep='last')
print(" done ")
df=orders.merge(reviews, how='left', on='order_id')
print("merged successfully")
print(len(df),len(orders))
print(df.info())
df.dropna(subset=['review_score'], inplace=True)
print(df.info())
df.groupby('review_score')['delay_days'].mean().plot.bar(title='Average delay by review score', ylabel='Average delay (days)', xlabel='Review score')
plt.show()
print("maximum dalys ")
print(df['delay_days'].max())
print(df[df['delay_days']==df['delay_days'].max()][['order_id','customer_id','delay_days','review_score']])
print("minimum dalys ")
print(df['delay_days'].min())
print(df[df['delay_days']==df['delay_days'].min()][['order_id','customer_id','delay_days','review_score']])
print('average delay days :', df['delay_days'].mean())
print('median delay days :', df['delay_days'].median())
print('standard deviation of delay days :', df['delay_days'].std())
# creating buckets for delay days 
bin=[-np.inf,-10,-1,1,20,np.inf]
labels=['very early','early','on time','late','very late']
df['delay_days_bucket']=pd.cut(df['delay_days'], bins=bin, labels=labels)
print(df)
df.groupby('delay_days_bucket')['review_score'].mean().plot.bar(title='Average review score by delay days bucket', ylabel='Average review score', xlabel='Delay days bucket')
plt.show()
df.groupby('delay_days_bucket')['delay_days_bucket'].count().plot.bar(title='Count of orders by delay days bucket', ylabel='Count of orders', xlabel='Delay days bucket')
plt.show()
#finding late orders and the april month deliveries
df["purch_m"] = pd.to_datetime(df["order_purchase_timestamp"]).dt.to_period("M")
df["deliv_m"] = pd.to_datetime(df["order_delivered_customer_date"]).dt.to_period("M")

# Helper function taaki baar-baar lambda na likhna pade
is_late = lambda x: x.isin(["late", "very late"])

for col in ["purch_m", "deliv_m"]:
    t = df.groupby(col, observed=False).agg(
        n=("order_id", "count"),
        late=("delay_days_bucket", lambda x: is_late(x).sum()),
        late_pct=("delay_days_bucket", lambda x: is_late(x).mean()),
        median_delay=("delay_days", "median"),
    )
    t["late_pct"] = (t["late_pct"] * 100).round(1)
    print(t, "\n")

# Purchase month and delay days bucket median seller and carrier days
df["seller_days"] = (
    pd.to_datetime(df["order_delivered_carrier_date"])
    - pd.to_datetime(df["order_purchase_timestamp"])
).dt.days
df["carrier_days"] = (
    pd.to_datetime(df["order_delivered_customer_date"])
    - pd.to_datetime(df["order_delivered_carrier_date"])
).dt.days

print(
    df.groupby(["purch_m", "delay_days_bucket"], observed=False)[
        ["seller_days", "carrier_days"]
    ]
    .median()
    .loc["2017-10":"2018-04"]
)

# =====================================================================================
def period(m):
    if m <= pd.Period("2017-10"):
        return "baseline"
    if m <= pd.Period("2018-08"):
        return "spike" if str(m) in ["2017-11", "2018-02", "2018-03"] else "elevated"
    return "exclude"


df["period"] = df["purch_m"].apply(period)
df = df[df["period"] != "exclude"].copy()

print(
    df.groupby("period").agg(
        n=("order_id", "count"),
        late_pct=("delay_days_bucket", lambda x: is_late(x).mean()),
        seller_days=("seller_days", "median"),
        carrier_days=("carrier_days", "median"),
    )
)

# Summary of estimated days, total days and carrier days (.dt.days add kiya hai)
df["est_days"] = (
    pd.to_datetime(df["order_estimated_delivery_date"])
    - pd.to_datetime(df["order_purchase_timestamp"])
).dt.days
df["total_days"] = (
    pd.to_datetime(df["order_delivered_customer_date"])
    - pd.to_datetime(df["order_purchase_timestamp"])
).dt.days

print(
    df.groupby("period").agg(
        n=("order_id", "count"),
        late_pct=("delay_days_bucket", lambda x: is_late(x).mean()),
        est_days_med=("est_days", "median"),
        total_days_med=("total_days", "median"),
        carrier_mean=("carrier_days", "mean"),
        carrier_p90=("carrier_days", lambda s: s.quantile(0.9)),
    )
)

print(df.groupby(["period", "delay_days_bucket"], observed=False).size().unstack())

# State-level spike analysis
cust = pd.read_sql("SELECT customer_id, customer_state FROM customers", conn)
d = df.merge(cust, on="customer_id")

t = (
    d.groupby(["customer_state", "period"])
    .agg(
        n=("order_id", "count"),
        late_pct=("delay_days_bucket", lambda x: is_late(x).mean()),
    )
    .unstack("period")
)

t = t[t[("n", "baseline")] >= 200]  # Chhote states hata do
print((t["late_pct"] * 100).round(1).sort_values("spike", ascending=False))

# Correcting / verifying late orders count
df["late"] = is_late(df["delay_days_bucket"])
data_for_orders=pd.read_sql("SELECT * FROM ORDERS WHERE order_status='delivered'", conn)
data_reviews=pd.read_sql("SELECT * FROM order_reviews", conn)
cols = ["order_id", "customer_id", "customer_state", "order_purchase_timestamp",
        "purch_m", "delay_days", "delay_days_bucket", "review_score",
        "seller_days", "carrier_days", "period","delay_days"]
out = d[cols].copy()
out["purch_m"] = out["purch_m"].astype(str)   # Period type CSV mein dikkat deta hai
out.to_csv("delivery_clean.csv", index=False)
count_september = len(out[(out["purch_m"] == "2016-09") & out["delay_days_bucket"].isin(["late", "very late"])])
print(f"September 2016 mein late orders: {count_september}")
