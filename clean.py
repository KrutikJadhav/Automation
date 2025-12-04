import pandas as pd
import re

def filter_medicare_data(input_file, output_file, remaining_output_file):
    """
    Filter data based on specified conditions:
    - Chart Name: not #N/A
    - Insurance Company: MEDICARE
    - Patient CPT Codes: not blank
    - HMO/MA Data: No
    - MSP Data: No
    Also saves the remaining (non-matching) data to a separate Excel file.
    """
    
    # Read Excel file
    df = pd.read_excel(input_file, sheet_name='Sheet1')
    print(f"Original data shape: {df.shape}")
    
    # Clean column names
    df.columns = [col.strip() for col in df.columns]
    
    # Define conditions
    conditions = []
    
    # Condition 1: Chart Name not #N/A and not empty
    if 'Chart Name' in df.columns:
        chart_name_condition = (~df['Chart Name'].isna()) & (df['Chart Name'] != '') & (df['Chart Name'] != '#N/A')
        conditions.append(chart_name_condition)
        print(f"Chart Name condition: {chart_name_condition.sum()} rows")
    
    # Condition 2: Insurance Company is MEDICARE
    if 'Insurance Company' in df.columns:
        insurance_condition = df['Insurance Company'].str.upper() == 'MEDICARE'
        conditions.append(insurance_condition)
        print(f"Insurance Company condition: {insurance_condition.sum()} rows")
    
    # Condition 3: Patient CPT Codes not blank
    if 'Patient CPT Codes' in df.columns:
        cpt_condition = (~df['Patient CPT Codes'].isna()) & (df['Patient CPT Codes'] != '')
        conditions.append(cpt_condition)
        print(f"Patient CPT Codes condition: {cpt_condition.sum()} rows")
    
    # Condition 4: HMO/MA Data is No
    if 'HMO/MA Data' in df.columns:
        hmo_condition = df['HMO/MA Data'].str.upper() == 'NO'
        conditions.append(hmo_condition)
        print(f"HMO/MA Data condition: {hmo_condition.sum()} rows")
    
    # Condition 5: MSP Data is No
    if 'MSP Data' in df.columns:
        msp_condition = df['MSP Data'].str.upper() == 'NO'
        conditions.append(msp_condition)
        print(f"MSP Data condition: {msp_condition.sum()} rows")
    
    # Apply conditions
    if conditions:
        combined_condition = conditions[0]
        for condition in conditions[1:]:
            combined_condition = combined_condition & condition
        
        filtered_df = df[combined_condition].copy()
        remaining_df = df[~combined_condition].copy()
        
        print(f"Filtered data shape: {filtered_df.shape}")
        print(f"Remaining data shape: {remaining_df.shape}")
        
        # Save both filtered and remaining data
        filtered_df.to_excel(output_file, index=False)
        remaining_df.to_excel(remaining_output_file, index=False)
        
        print(f"✅ Filtered data saved to: {output_file}")
        print(f"📁 Remaining data saved to: {remaining_output_file}")
        
        if len(filtered_df) > 0:
            print("\nFiltered Data Sample:")
            if 'First name' in filtered_df.columns:
                print(f"First few patients: {filtered_df['First name'].iloc[:5].tolist()}")
            
            if 'Insurance Company' in filtered_df.columns:
                insurance_counts = filtered_df['Insurance Company'].value_counts()
                print("\nInsurance Company distribution in filtered data:")
                print(insurance_counts)
        else:
            print("No rows matched all the specified conditions.")
        
        return filtered_df, remaining_df
    
    else:
        print("⚠️ No conditions could be applied. Please check column names.")
        return pd.DataFrame(), pd.DataFrame()


def main():
    input_file = "Input_Details.xlsx"
    output_file = "Filtered_Medicare_Data.xlsx"
    remaining_output_file = "Remaining_Data.xlsx"
    
    filtered_data, remaining_data = filter_medicare_data(input_file, output_file, remaining_output_file)
    
    if not filtered_data.empty:
        print(f"\n✅ Successfully created filtered Excel file with {len(filtered_data)} rows")
    else:
        print("\n❌ No data matched the filtering criteria")
    
    if not remaining_data.empty:
        print(f"ℹ️ Remaining data file created with {len(remaining_data)} rows")
    else:
        print("✅ No remaining data — all rows matched the filter conditions")


if __name__ == "__main__":
    main()
