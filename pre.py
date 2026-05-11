import pandas as pd
import glob
import os
import re
from sqlalchemy import create_engine
from sqlalchemy import types

files = glob.glob(os.path.join( "**", "*.xlsx"), recursive=True)
bengali_months = ['BAISAKH', 'JAISTHA', 'ASAR', 'SRABAN', 'BHADRA', 'ASWIN', 
                      'KARTIK', 'AGRAN', 'POUS', 'MAGH', 'FALGUN', 'CHAITRA']
engine = create_engine("mysql+mysqlconnector://root:PAIN2000@localhost:3306/Dutta_Sons_Sales_DB")

for file_name in files:
    for month_name in bengali_months:
        df = pd.read_excel(file_name, sheet_name=month_name, header=[1])
        yr_list = pd.read_excel(file_name, sheet_name = month_name, nrows = 1).columns.tolist()

        yr = int(re.search(r'\d{4}', " ".join(map(str, yr_list))).group())

        df_subset = df.loc[:, :'NET BALANCE']

        mask = df_subset['DATE'] == 'TOTAL'
        if mask.any():
            cutoff_idx = df_subset[mask].index[0]
            df_subset = df_subset.iloc[:cutoff_idx]
        
        df_subset.fillna(0, inplace=True)
        
        df_subset['DATE'].iloc[0] = 1
        df_subset['DATE'] = df_subset['DATE'].astype(int)

        df_subset[df_subset.columns.drop('DATE')] = df_subset[df_subset.columns.drop('DATE')].astype(float)
        
        df_subset.to_sql(
        name=f'{yr}_{month_name}',
        con=engine,
        if_exists='replace',
        index=False,
        method='multi')