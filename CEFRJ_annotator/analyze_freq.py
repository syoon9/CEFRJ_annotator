import numpy as np
import pandas as pd

def concat_sentences(sentence_data):
    dfList = []
    total_num_words = 0
    for sent_id in sentence_data:
       sent_df = sentence_data[sent_id]
       # Calculate the total word count of each sentence
       sentlen  = len(np.unique(sent_df['word_id'].tolist()))
       total_num_words += sentlen
       dfList.append(sent_df)

    # get one input dataframe including all sentences
    input_df = pd.concat(dfList, axis=0)
    return input_df, total_num_words


def get_cefr_distribution(input_df, total_num_words):
    """
    Get the CEFR pattern frequency and normalized_frequency.

    Parameters:
    input_df (pd.DataFrame): The input DataFrame with columns ['word_id', 'CEFRLevel', 'grammatical_category', 'grammatical_item'].
    total_num_words (int): The number of words in the input text

    Returns:
    pd.DataFrame: A DataFrame with index = CEFR and columns = ['CEFRJ_id', 'grammatical_item', 'count', 'normalized_count'].
    """
     
    # Group by 'CEFR' and 'grammatical_item' to count occurrences
    grouped = input_df.groupby(['CEFRLevel', 'grammatical_item']).size().reset_index(name='count')
    
    # Calculate normalized count
    grouped['normalized_count'] = (grouped['count'] / total_num_words) * 100
   
    grouped_sorted = grouped.sort_values(by='CEFRLevel', ascending=False) 
    output_df = grouped_sorted
    
    # Reorder columns
    output_df = output_df[['CEFRLevel', 'grammatical_item', 'count', 'normalized_count']]
    
    return output_df


def reorganize_dataframes(data_dict):
    """
    Combines multiple DataFrames from a dictionary into a single DataFrame.

    Args:
        data_dict (dict): A dictionary where keys are categories (str)
                         and values are pandas DataFrames.

    Returns:
        pandas.DataFrame: A new DataFrame with the original data,
                          plus a 'category' column derived from the dictionary keys.
    """
    # Create an empty list to store the new rows
    rows_list = []

    # Iterate through the dictionary of dataframes
    for category, df in data_dict.items():
        # Get the existing column names from the current dataframe
        original_columns = df.columns

        # Iterate through each row of the current dataframe
        for index, row in df.iterrows():
            # Create a new dictionary for the new row
            new_row = {}
            
            # Add the category from the dictionary key
            new_row['Category'] = category

            # Add the data from the original row, preserving column names
            for col in original_columns:
                new_row[col] = row[col]
            
            # Append the new row dictionary to our list
            rows_list.append(new_row)

    # Create the final DataFrame from the list of rows
    result_df = pd.DataFrame(rows_list)

    # reorder columns
    result_df = result_df[['Category', 'CEFRLevel', 'grammatical_item', 'count', 'normalized_count']]

    return result_df

def get_distribution_by_grammatical_category(input_df, total_num_words):
    categories = set(input_df['grammatical_category'].tolist())
    sorted_categories =  [idx for idx in sorted(categories) if idx != 'ELSE'] + ['ELSE']
    analysis_by_categories = {}

    grouped = input_df.groupby('grammatical_category')
    for c in sorted_categories:
        sub_df = grouped.get_group(c)
        df_output = get_cefr_distribution(sub_df, total_num_words)
        analysis_by_categories[c] = df_output
    return analysis_by_categories


def analyze_one(sentence_data):
    input_df, total_num_words = concat_sentences(sentence_data)
    all_df = get_cefr_distribution(input_df, total_num_words)
    analysis_by_categories = get_distribution_by_grammatical_category(input_df, total_num_words)
    category_analysis_df =  reorganize_dataframes(analysis_by_categories)
    return all_df, category_analysis_df


   
