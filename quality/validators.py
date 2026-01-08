"""
Data Quality Validators using Great Expectations

Validates data quality using Great Expectations framework.
"""

import great_expectations as ge
from great_expectations.core import ExpectationSuite
from great_expectations.dataset import PandasDataset
from typing import Dict, List, Optional
import pandas as pd
import json
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataQualityValidator:
    """Validates data quality using Great Expectations."""
    
    def __init__(self, context_root_dir: str = "./great_expectations"):
        self.context = ge.get_context(context_root_dir=context_root_dir)
        
    def create_expectation_suite(self, suite_name: str, expectations: List[Dict]) -> ExpectationSuite:
        """Create an expectation suite."""
        suite = self.context.create_expectation_suite(
            expectation_suite_name=suite_name,
            overwrite_existing=True
        )
        
        for expectation in expectations:
            suite.add_expectation(expectation)
        
        self.context.save_expectation_suite(suite, suite_name)
        return suite
        
    def validate_dataframe(self, df: pd.DataFrame, suite_name: str) -> Dict:
        """Validate a DataFrame against an expectation suite."""
        logger.info(f"Validating DataFrame against suite: {suite_name}")
        
        # Create validator
        validator = self.context.get_validator(
            batch_request={
                "datasource_name": "pandas_datasource",
                "data_asset_name": "dataframe"
            },
            expectation_suite_name=suite_name
        )
        
        # Validate
        results = validator.validate(df)
        
        # Process results
        validation_result = {
            "suite_name": suite_name,
            "success": results.success,
            "statistics": results.statistics,
            "results": [
                {
                    "expectation_type": result.expectation_config.expectation_type,
                    "success": result.success,
                    "result": result.result
                }
                for result in results.results
            ],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return validation_result
        
    def validate_table(self, table_name: str, suite_name: str, connection_string: str) -> Dict:
        """Validate a database table."""
        logger.info(f"Validating table {table_name} against suite: {suite_name}")
        
        validator = self.context.get_validator(
            batch_request={
                "datasource_name": "sql_datasource",
                "data_asset_name": table_name
            },
            expectation_suite_name=suite_name
        )
        
        results = validator.validate()
        
        validation_result = {
            "table_name": table_name,
            "suite_name": suite_name,
            "success": results.success,
            "statistics": results.statistics,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return validation_result
        
    def check_null_percentage(self, df: pd.DataFrame, column: str, threshold: float = 0.1) -> bool:
        """Check if null percentage exceeds threshold."""
        null_pct = df[column].isnull().sum() / len(df)
        return null_pct <= threshold
        
    def check_uniqueness(self, df: pd.DataFrame, column: str) -> bool:
        """Check if column values are unique."""
        return df[column].is_unique
        
    def check_value_range(self, df: pd.DataFrame, column: str, min_val: float, max_val: float) -> bool:
        """Check if column values are within range."""
        return df[column].between(min_val, max_val).all()
        
    def check_referential_integrity(self, df: pd.DataFrame, column: str, 
                                   reference_df: pd.DataFrame, reference_column: str) -> bool:
        """Check referential integrity."""
        return df[column].isin(reference_df[reference_column]).all()


def create_common_expectations() -> List[Dict]:
    """Create common expectation configurations."""
    return [
        {
            "expectation_type": "expect_column_values_to_not_be_null",
            "kwargs": {"column": "id"}
        },
        {
            "expectation_type": "expect_column_values_to_be_unique",
            "kwargs": {"column": "id"}
        },
        {
            "expectation_type": "expect_column_values_to_be_of_type",
            "kwargs": {"column": "id", "type_": "string"}
        },
        {
            "expectation_type": "expect_table_row_count_to_be_between",
            "kwargs": {"min_value": 1, "max_value": None}
        }
    ]


def main():
    """Example usage."""
    validator = DataQualityValidator()
    
    # Create sample data
    df = pd.DataFrame({
        "id": ["1", "2", "3"],
        "name": ["Alice", "Bob", "Charlie"],
        "age": [25, 30, 35]
    })
    
    # Create expectation suite
    expectations = create_common_expectations()
    suite = validator.create_expectation_suite("test_suite", expectations)
    
    # Validate
    results = validator.validate_dataframe(df, "test_suite")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
