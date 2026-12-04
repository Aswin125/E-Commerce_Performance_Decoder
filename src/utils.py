import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from dotenv import load_dotenv
import psycopg2 as pg
import os
load_dotenv()

def get_connection():
    
    conn_pg = pg.connect(
    host=os.getenv("db_host"),
    port=os.getenv("db_port"),
    database=os.getenv("db_name"),
    user=os.getenv("db_user"),
    password=os.getenv("db_password")
)
    return conn_pg


def run_query(query):
    
    connection = get_connection()
    cursor = connection.cursor()
    
    try:
        cursor.execute(query)
    
        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchall()
    
        return pd.DataFrame(rows, columns=columns)
    
    finally:
        cursor.close()
        connection.close()

def load_csv_data(dataset)-> dict:
    #Defining raw data set path
    dataset_path = r"C:\Users\Aswin\GUVI\E-Commerce Performance Decoder\data\raw"

    data = {}
    for i in dataset:
        s ="_".join(i.split("_")[1:-1])
        df = pd.read_csv(f'{dataset_path}/{i}')
        data[s] = df
    return data

def display_data(data):
    for i,j in data.items():
        print(f"Dataset: {i.upper()}")
        display(j.head())

# Let's understand the structure of each dataset and check for shape, columns and data types
def check_data_structure(data):
    for name, dataset in data.items():
        print(f"Dataset: {name.upper()}\n")
        print(f"Shape: {dataset.shape}\n")
        info = dataset.info() 
        print(f"{info}  \n")

def describe_data(data):
    for name, dataset in data.items():
        print(f"Dataset: {name.upper()}")
        describe_numeric = dataset.describe().T
        describe_object = dataset.describe(include='object').T  
        print(f"Describe (Numeric):\n{display(describe_numeric)}\n")
        print(f"Describe (Object):\n{display(describe_object)}\n")

def load_cleaned_data(checked_data):
    for name, dataset in checked_data.items():
        dataset.to_csv(f"C:/Users/Aswin/GUVI/E-Commerce Performance Decoder/data/cleaned/{name}_cleaned.csv", index=False)

#Let's check for unique values in each categorical column of the datasets. If a categorical column has less than 10 unique values, we will print the dataset name, column name, and the unique values.
def unique_data(checked_data):
    for name, dataset in checked_data.items():
        for col in dataset.select_dtypes(include=['object','str']).columns:
            unique_values = dataset[col].unique().tolist()
            if len(unique_values) < 10:
                print(f"Dataset: {name.upper()}, Column: {col}, Unique Values: {unique_values}")

# Identify  Outliers and Skewness in the numerical columns of the datasets. We will apply log transformation to the numerical columns and plot the distribution and boxplot of the log-transformed numerical features. We will also print the skewness of the log-transformed numerical features.
def identify_outliers(data):
    for name, dataset in data.items():

        # Select numerical columns
        numerical_cols = dataset.select_dtypes(include=np.number).columns

        if len(numerical_cols) == 0:
            print(f"No numerical columns found in {name}")
            continue

        # Apply log transformation only to non-negative columns
        data = dataset[numerical_cols].copy()


        for col in numerical_cols:
            if (data[col] >= 0).all():
                data[col] = np.log1p(data[col])
        skew = data.skew()

        # Plot
        fig, ax = plt.subplots(1, 2,figsize=(14,6))

        sns.histplot(
            data,
            kde=True,
            ax=ax[0])
    
        sns.boxplot(
            data=data,
            ax=ax[1]
        )
    
        plt.suptitle(
        f"Log-Transformed Numerical Features ({name.upper()}) and Skewness: {skew.round(2).to_dict()}",
        fontsize=12,
        fontweight="bold"
        )
        ax[0].set_title("Distribution")
        ax[1].set_title("Outliers")

        plt.xticks(rotation=45, ha="right")
    
        plt.tight_layout()
        plt.show()


def date_time_formatting(checked_data):
    for name, dataset in checked_data.items():
        date_columns = dataset.select_dtypes(include= ['datetime64[ns]']).columns.to_list()
        for col in date_columns:
             dataset[col] = pd.to_datetime(dataset[col], format='%Y-%m-%d', errors= 'coerce')

DATE_COLUMNS = {
    "orders": ["order_purchase_timestamp", "order_approved_at",
               "order_delivered_carrier_date", "order_delivered_customer_date",
               "order_estimated_delivery_date"],
    "order_items": ["shipping_limit_date"],
    "order_reviews": ["review_answer_timestamp", "review_creation_date"],
}
SKIP_FILL = {"review_comment_title", "review_comment_message", "product_category_name"}

def handle_invalid_values(checked_data):
    # 1. dates become real datetimes first, so missing dates stay NaT
    for name, cols in DATE_COLUMNS.items():
        for col in cols:
            checked_data[name][col] = pd.to_datetime(checked_data[name][col], errors="coerce")

    for name, dataset in checked_data.items():
        numeric_columns = dataset.select_dtypes(include=[np.number]).columns.to_list()
        string_columns = [c for c in dataset.select_dtypes(include=[object, str]).columns
                          if c not in SKIP_FILL]

        dataset.replace([np.inf, -np.inf, " ", ""], np.nan, inplace=True)
        dataset[numeric_columns] = dataset[numeric_columns].fillna(dataset[numeric_columns].mean())
        dataset[string_columns] = dataset[string_columns].fillna(dataset[string_columns].mode().iloc[0])


# Let's check for null values and duplicates in each dataset and also get the summary statistics for numeric and object columns
def data_quality_analysis(data):
    for name, dataset in data.items():
        print(f"Dataset: {name.upper()}")
        if dataset.isnull().sum().any() > 0:
            print(f"Null Values Available:\n{dataset.isnull().sum()}\n")
        else:
            print("No Null Values\n")
        if dataset.duplicated().sum() > 0:
            print(f"Duplicate Rows Available on {name} {dataset.duplicated().sum()}\n")
        else:
            print("No Duplicate Rows\n")
            
def handle_nulls_and_duplicates(data):
    primary_keys = {
    "customers": ["customer_id"],
    "orders": ["order_id"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "order_payments": ["payment_sequential"],
    "order_reviews": ["review_id"],
    "geolocation": ["geolocation_zip_code_prefix"],
    "category_name": ["product_category_name"],
    "order_items": ["order_id", "order_item_id"]
}
    for name, dataset in data.items():
        if dataset[primary_keys[name]].isna().sum().any() > 0:
            dataset.dropna(subset=primary_keys[name], inplace=True)
        if dataset.duplicated().sum() > 0:
            dataset.drop_duplicates(inplace=True)

def remove_orphan_foreign_keys():
    """
    Removes child rows whose parent IDs do not exist.

    Run this BEFORE adding foreign key constraints.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cleanup_queries = [
        # Remove order items with missing order, product, or seller
        """
        DELETE FROM order_items oi
        WHERE NOT EXISTS (
            SELECT 1 FROM orders o
            WHERE o.order_id = oi.order_id
        )
           OR NOT EXISTS (
            SELECT 1 FROM products p
            WHERE p.product_id = oi.product_id
        )
           OR NOT EXISTS (
            SELECT 1 FROM sellers s
            WHERE s.seller_id = oi.seller_id
        );
        """,

        # Remove orders with missing customers
        """
        DELETE FROM orders o
        WHERE NOT EXISTS (
            SELECT 1 FROM customers c
            WHERE c.customer_id = o.customer_id
        );
        """,

        # Remove order payments with missing orders
        """
        DELETE FROM order_payments op
        WHERE NOT EXISTS (
            SELECT 1 FROM orders o
            WHERE o.order_id = op.order_id
        );
        """,

        # Remove order reviews with missing orders
        """
        DELETE FROM order_reviews r
        WHERE NOT EXISTS (
            SELECT 1 FROM orders o
            WHERE o.order_id = r.order_id
        );
        """
    ]

    labels = [
        "order_items",
        "orders",
        "order_payments",
        "order_reviews",
        "customers", "sellers","products"
    ]

    try:
        for label, query in zip(labels, cleanup_queries):
            cursor.execute(query)
            removed = cursor.rowcount
            print(f"{label}: removed {removed} orphan row(s)")

        connection.commit()
        print("Orphan foreign-key rows removed successfully.")

    except Exception as e:
        connection.rollback()
        print("Error while removing orphan rows:", e)

    finally:
        cursor.close()
        connection.close()