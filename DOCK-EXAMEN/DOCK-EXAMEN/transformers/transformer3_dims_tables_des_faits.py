import pandas as pd

if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer

@transformer
def prepare_dimensions_and_facts(data, *args, **kwargs):
    """
    Prepares dimensions and fact tables based on the SQL schema.
    - Dimensions: Discount, Geography, Customer, Product, Date, Shipping Mode, Returned, Order Priority.
    - Fact Tables: Orders, Shipping, Bridge.
    """
    # Load DataFrames from Transformer 2
    orders_df, country_df, returns_df, discount_df, dim_geographie = data

    # ---- Dimensions ----

    # 1. Discount Dimension
    dim_discount = discount_df[['discount_id', 'discount_name', 'discount_amount']].drop_duplicates()

    # 2. Geography Dimension
    if 'geo_id' not in dim_geographie.columns:
        dim_geographie['geo_id'] = dim_geographie.index + 1  # Add unique geo_id
    dim_geographie = dim_geographie.drop_duplicates()

    # 3. Customer Dimension
    dim_customer = orders_df[['customer_id', 'customer_name', 'customer_segment']].drop_duplicates()

    # 4. Product Dimension
    dim_product = orders_df[['product_id', 'product_name', 'product_category', 'product_subcategory', 'product_price']].drop_duplicates()

    # 5. Date Dimension
    dim_date = orders_df[['order_date']].drop_duplicates()
    dim_date['date_id'] = pd.factorize(dim_date['order_date'])[0] + 1  # Generate unique IDs for dates

    # 6. Shipping Mode Dimension
    dim_shipping_mode = orders_df[['ship_mode']].drop_duplicates().reset_index(drop=True)
    dim_shipping_mode['shipping_mode_id'] = dim_shipping_mode.index + 1

    # 7. Returned Dimension
    dim_returned = returns_df[['order_id', 'status']].drop_duplicates()
    dim_returned = dim_returned.rename(columns={'status': 'is_returned'})
    dim_returned['returned_value'] = dim_returned['is_returned'].apply(lambda x: 1 if x == 'Returned' else 0)

    # 8. Order Priority Dimension
    dim_order_priority = orders_df[['order_priority']].drop_duplicates()
    dim_order_priority['order_priority_id'] = pd.factorize(dim_order_priority['order_priority'])[0] + 1

    # ---- Fact Tables ----

    # 1. Fact Orders
    fact_orders = orders_df.merge(dim_geographie, how='left', on=['country_code', 'city', 'state'])
    fact_orders = fact_orders.merge(dim_discount, how='left', on='discount_id')
    fact_orders = fact_orders.merge(dim_returned, how='left', on='order_id')
    fact_orders = fact_orders.merge(dim_order_priority, how='left', on='order_priority')
    fact_orders = fact_orders[[
        'order_id', 'customer_id', 'product_id', 'geo_id', 'order_date', 'returned_value', 'discount_id',
        'order_priority_id', 'quantity_ordered', 'sales', 'discount_amount', 'net_sales'
    ]].drop_duplicates()

    # 2. Fact Shipping
    fact_shipping = orders_df[['order_id', 'ship_id', 'geo_id', 'quantity_ordered', 'shipping_cost', 'latitude', 'longitude']].drop_duplicates()

    # 3. Fact Bridge
    fact_bridge = orders_df[['order_id', 'ship_id']].drop_duplicates()

    # ---- Return DataFrames ----
    return (
        dim_discount,
        dim_geographie,
        dim_customer,
        dim_product,
        dim_date,
        dim_shipping_mode,
        dim_returned,
        dim_order_priority,
        fact_orders,
        fact_shipping,
        fact_bridge
    )
