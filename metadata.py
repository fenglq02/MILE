# Metadata Hub for MILE

METADATA = {
    "entities": {
        "department": {
            "description": "The organizational unit responsible for the business metrics.",
            "type": "categorical",
            "field": "department"
        },
        "metric": {
            "description": "The specific performance indicator being measured.",
            "field": "metric_name",
            "values": ["Revenue", "New Customers", "NPL Ratio"]
        }
    },
    "metrics_properties": {
        "Revenue": {"polarity": "positive", "unit": "CNY", "aggregation": "sum"},
        "New Customers": {"polarity": "positive", "unit": "count", "aggregation": "sum"},
        "NPL Ratio": {"polarity": "negative", "unit": "percentage", "aggregation": "average"}
    },
    "business_rules": {
        "Pareto_Threshold": 0.8,
        "Outlier_Sigma": 3
    }
}
