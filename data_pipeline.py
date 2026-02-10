"""
HR Data Preprocessing Pipeline
Milestone 1: Data Ingestion and Preprocessing

Platform-independent data preprocessing pipeline for HR employee attrition data.
Prepares data for downstream knowledge graph construction.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple
import warnings

warnings.filterwarnings('ignore')


class HRDataPipeline:
    """Complete data preprocessing pipeline for HR employee data."""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.raw_data = None
        self.processed_data = None
        self.employee_core = None
        self.department_ref = None
        self.job_role_ref = None
    
    def load_data(self) -> pd.DataFrame:
        """Load CSV file into pandas DataFrame."""
        print("=" * 60)
        print("STEP 1: DATA INGESTION")
        print("=" * 60)
        
        try:
            self.raw_data = pd.read_csv(self.file_path)
            print(f"✓ Successfully loaded data from: {self.file_path}")
            print(f"✓ Dataset shape: {self.raw_data.shape[0]} rows × {self.raw_data.shape[1]} columns")
            return self.raw_data
        except Exception as e:
            print(f"✗ Error loading data: {e}")
            raise
    
    def inspect_data(self) -> Dict:
        """Inspect and validate dataset structure."""
        print("\n" + "=" * 60)
        print("STEP 2: DATA INSPECTION & VALIDATION")
        print("=" * 60)
        
        if self.raw_data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        print(f"\n📊 Dataset Shape: {self.raw_data.shape}")
        print(f"📊 Total Records: {self.raw_data.shape[0]}")
        print(f"📊 Total Columns: {self.raw_data.shape[1]}")
        
        print("\n📋 Column Names and Data Types:")
        print("-" * 60)
        for idx, (col, dtype) in enumerate(zip(self.raw_data.columns, self.raw_data.dtypes), 1):
            print(f"{idx:2d}. {col:30s} → {dtype}")
        
        missing = self.raw_data.isnull().sum()
        if missing.sum() > 0:
            print("\n⚠️  Missing Values Detected:")
            print(missing[missing > 0])
        else:
            print("\n✓ No missing values detected")
        
        duplicates = self.raw_data.duplicated().sum()
        print(f"\n📌 Duplicate Records: {duplicates}")
        
        return {
            'shape': self.raw_data.shape,
            'columns': list(self.raw_data.columns),
            'dtypes': dict(self.raw_data.dtypes),
            'missing_values': dict(missing[missing > 0]),
            'duplicates': duplicates
        }
    
    def remove_duplicates(self, unique_id: str = 'EmployeeNumber') -> pd.DataFrame:
        """Remove duplicate records based on unique identifier."""
        print("\n" + "=" * 60)
        print("STEP 3: REMOVING DUPLICATES")
        print("=" * 60)
        
        initial_count = len(self.raw_data)
        self.raw_data = self.raw_data.drop_duplicates(subset=[unique_id], keep='first')
        final_count = len(self.raw_data)
        removed = initial_count - final_count
        
        print(f"✓ Initial records: {initial_count}")
        print(f"✓ Records after deduplication: {final_count}")
        print(f"✓ Duplicates removed: {removed}")
        
        return self.raw_data
    
    def handle_missing_values(self) -> pd.DataFrame:
        """Handle missing values: median for numeric, mode for categorical."""
        print("\n" + "=" * 60)
        print("STEP 4: HANDLING MISSING VALUES")
        print("=" * 60)
        
        numeric_cols = self.raw_data.select_dtypes(include=[np.number]).columns
        categorical_cols = self.raw_data.select_dtypes(include=['object']).columns
        
        for col in numeric_cols:
            if self.raw_data[col].isnull().sum() > 0:
                median_val = self.raw_data[col].median()
                self.raw_data[col].fillna(median_val, inplace=True)
                print(f"✓ Filled {col} (numeric) with median: {median_val}")
        
        for col in categorical_cols:
            if self.raw_data[col].isnull().sum() > 0:
                if len(self.raw_data[col].mode()) > 0:
                    mode_val = self.raw_data[col].mode()[0]
                    self.raw_data[col].fillna(mode_val, inplace=True)
                    print(f"✓ Filled {col} (categorical) with mode: {mode_val}")
                else:
                    self.raw_data[col].fillna('Unknown', inplace=True)
                    print(f"✓ Filled {col} (categorical) with: Unknown")
        
        print(f"\n✓ All missing values handled successfully")
        return self.raw_data
    
    def remove_irrelevant_columns(self) -> pd.DataFrame:
        """Remove columns with constant values."""
        print("\n" + "=" * 60)
        print("STEP 5: REMOVING IRRELEVANT COLUMNS")
        print("=" * 60)
        
        constant_cols = [col for col in self.raw_data.columns if self.raw_data[col].nunique() == 1]
        
        if constant_cols:
            print(f"✓ Removing constant columns: {constant_cols}")
            self.raw_data = self.raw_data.drop(columns=constant_cols)
        else:
            print("✓ No constant columns found")
        
        return self.raw_data
    
    def standardize_text(self) -> pd.DataFrame:
        """Standardize text formatting: trim spaces."""
        print("\n" + "=" * 60)
        print("STEP 6: STANDARDIZING TEXT FORMATTING")
        print("=" * 60)
        
        categorical_cols = self.raw_data.select_dtypes(include=['object']).columns
        
        for col in categorical_cols:
            self.raw_data[col] = self.raw_data[col].str.strip()
            print(f"✓ Standardized text in column: {col}")
        
        print(f"\n✓ Text formatting standardized for {len(categorical_cols)} columns")
        return self.raw_data
    
    def convert_yes_no_to_boolean(self) -> pd.DataFrame:
        """Convert Yes/No fields to boolean values."""
        print("\n" + "=" * 60)
        print("STEP 7: CONVERTING YES/NO TO BOOLEAN")
        print("=" * 60)
        
        yes_no_cols = []
        for col in self.raw_data.columns:
            unique_vals = self.raw_data[col].unique()
            if len(unique_vals) <= 3 and any(str(v).lower() in ['yes', 'no', 'y', 'n'] for v in unique_vals):
                yes_no_cols.append(col)
        
        for col in yes_no_cols:
            self.raw_data[col] = self.raw_data[col].map({
                'Yes': True, 'yes': True, 'Y': True,
                'No': False, 'no': False, 'N': False
            })
            print(f"✓ Converted {col} to boolean")
        
        print(f"\n✓ Converted {len(yes_no_cols)} columns to boolean")
        return self.raw_data
    
    def ensure_correct_datatypes(self) -> pd.DataFrame:
        """Ensure correct data types for all columns."""
        print("\n" + "=" * 60)
        print("STEP 8: ENSURING CORRECT DATA TYPES")
        print("=" * 60)
        
        categorical_fields = ['Department', 'EducationField', 'Gender', 'JobRole', 
                             'MaritalStatus', 'BusinessTravel']
        
        for col in categorical_fields:
            if col in self.raw_data.columns:
                self.raw_data[col] = self.raw_data[col].astype('category')
                print(f"✓ Converted {col} to category type")
        
        numeric_fields = ['Age', 'DailyRate', 'DistanceFromHome', 'MonthlyIncome', 
                         'TotalWorkingYears', 'YearsAtCompany']
        
        for col in numeric_fields:
            if col in self.raw_data.columns:
                self.raw_data[col] = pd.to_numeric(self.raw_data[col], errors='coerce')
                print(f"✓ Ensured {col} is numeric")
        
        print(f"\n✓ Data types corrected successfully")
        return self.raw_data
    
    def transform_data(self) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Transform data into schema-ready structures."""
        print("\n" + "=" * 60)
        print("STEP 9: DATA TRANSFORMATION")
        print("=" * 60)
        
        core_columns = ['EmployeeNumber', 'Age', 'Gender', 'MaritalStatus', 
                       'DistanceFromHome', 'MonthlyIncome', 'TotalWorkingYears', 
                       'YearsAtCompany', 'Attrition']
        
        self.employee_core = self.raw_data[[col for col in core_columns if col in self.raw_data.columns]].copy()
        print(f"✓ Created employee core table with {len(self.employee_core.columns)} columns")
        
        if 'Department' in self.raw_data.columns:
            self.department_ref = pd.DataFrame({
                'DepartmentID': range(1, self.raw_data['Department'].nunique() + 1),
                'DepartmentName': sorted(self.raw_data['Department'].unique())
            })
            print(f"✓ Created department reference with {len(self.department_ref)} departments")
        
        if 'JobRole' in self.raw_data.columns:
            self.job_role_ref = pd.DataFrame({
                'JobRoleID': range(1, self.raw_data['JobRole'].nunique() + 1),
                'JobRoleName': sorted(self.raw_data['JobRole'].unique())
            })
            print(f"✓ Created job role reference with {len(self.job_role_ref)} roles")
        
        return self.employee_core, self.department_ref, self.job_role_ref
    
    def normalize_categorical_values(self) -> pd.DataFrame:
        """Normalize categorical values to avoid redundancy."""
        print("\n" + "=" * 60)
        print("STEP 10: NORMALIZING CATEGORICAL VALUES")
        print("=" * 60)
        
        categorical_cols = self.raw_data.select_dtypes(include=['object', 'category']).columns
        
        for col in categorical_cols:
            if self.raw_data[col].dtype == 'object':
                self.raw_data[col] = self.raw_data[col].str.strip().str.replace(r'\s+', ' ', regex=True)
            
            unique_count = self.raw_data[col].nunique()
            print(f"✓ Normalized {col}: {unique_count} unique values")
        
        print(f"\n✓ Categorical normalization complete")
        return self.raw_data
    
    def enrich_data(self) -> pd.DataFrame:
        """Enrich dataset with derived features."""
        print("\n" + "=" * 60)
        print("STEP 11: DATA ENRICHMENT")
        print("=" * 60)
        
        if 'TotalWorkingYears' in self.raw_data.columns:
            self.raw_data['ExperienceLevel'] = pd.cut(
                self.raw_data['TotalWorkingYears'],
                bins=[-1, 2, 5, 10, 20, 100],
                labels=['Entry', 'Junior', 'Mid', 'Senior', 'Expert']
            )
            print(f"✓ Created ExperienceLevel categories")
            print(f"   Distribution: {dict(self.raw_data['ExperienceLevel'].value_counts())}")
        
        if 'MonthlyIncome' in self.raw_data.columns:
            self.raw_data['SalaryLevel'] = pd.cut(
                self.raw_data['MonthlyIncome'],
                bins=[-1, 3000, 6000, 10000, 20000, 100000],
                labels=['Low', 'Medium', 'High', 'Very High', 'Executive']
            )
            print(f"✓ Created SalaryLevel categories")
            print(f"   Distribution: {dict(self.raw_data['SalaryLevel'].value_counts())}")
        
        if 'Age' in self.raw_data.columns:
            self.raw_data['AgeGroup'] = pd.cut(
                self.raw_data['Age'],
                bins=[0, 25, 35, 45, 55, 100],
                labels=['18-25', '26-35', '36-45', '46-55', '56+']
            )
            print(f"✓ Created AgeGroup categories")
        
        print(f"\n✓ Data enrichment complete - added 3 new features")
        return self.raw_data
    
    def final_validation(self) -> Dict:
        """Perform final validation checks and print summary."""
        print("\n" + "=" * 60)
        print("STEP 12: FINAL VALIDATION & SUMMARY")
        print("=" * 60)
        
        self.processed_data = self.raw_data.copy()
        
        missing_check = self.processed_data.isnull().sum().sum()
        print(f"\n✓ Missing values: {missing_check}")
        
        print(f"\n✓ Data Types Summary:")
        print(self.processed_data.dtypes.value_counts())
        
        print(f"\n✓ Statistical Summary:")
        print(self.processed_data.describe())
        
        print(f"\n✓ Final Dataset Shape: {self.processed_data.shape}")
        print(f"✓ Total Records: {self.processed_data.shape[0]}")
        print(f"✓ Total Features: {self.processed_data.shape[1]}")
        
        return {
            'final_shape': self.processed_data.shape,
            'missing_values': missing_check,
            'columns': list(self.processed_data.columns),
            'dtypes': dict(self.processed_data.dtypes)
        }
    
    def run_pipeline(self) -> pd.DataFrame:
        """Execute the complete data preprocessing pipeline."""
        print("\n" + "🚀" * 30)
        print("STARTING DATA PREPROCESSING PIPELINE")
        print("🚀" * 30)
        
        self.load_data()
        self.inspect_data()
        self.remove_duplicates()
        self.handle_missing_values()
        self.remove_irrelevant_columns()
        self.standardize_text()
        self.convert_yes_no_to_boolean()
        self.ensure_correct_datatypes()
        self.transform_data()
        self.normalize_categorical_values()
        self.enrich_data()
        self.final_validation()
        
        print("\n" + "✅" * 30)
        print("PIPELINE EXECUTION COMPLETED SUCCESSFULLY")
        print("✅" * 30)
        
        return self.processed_data
    
    def save_processed_data(self, output_path: str = None):
        """Save the processed dataset to CSV."""
        if output_path is None:
            output_path = self.file_path.replace('.csv', '_processed.csv')
        
        self.processed_data.to_csv(output_path, index=False)
        print(f"\n💾 Processed data saved to: {output_path}")


def main():
    """Main execution function."""
    dataset_path = r"c:\Users\padha\Desktop\Knowledgt graph\MileStone-1\Raw_data.csv"
    
    pipeline = HRDataPipeline(dataset_path)
    processed_data = pipeline.run_pipeline()
    
    output_path = r"c:\Users\padha\Desktop\Knowledgt graph\MileStone-1\HR_Employee_Data_Processed.csv"
    pipeline.save_processed_data(output_path)


if __name__ == "__main__":
    main()

