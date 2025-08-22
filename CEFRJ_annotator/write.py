import json
import pandas as pd

def write_json(output, output_json_path):
    # Write data to JSON file
    with open(out_json_path, "w", encoding="utf-8") as out_file:
        output = json.dumps(data,  ensure_ascii=True, indent=2)
        out_file.write(output)

def highlight_na(val):
    return '' if pd.isna(val) else val

def create_annotated_dataframe(original_sentence: str, cefrj_annotation: dict) -> pd.DataFrame:
    """
    Creates a Pandas DataFrame where each row corresponds to a word in the
    original sentence, and includes associated CEFRJ annotation details.

    The annotation details (pattern_id, expression, actual_phrase) are mapped
    to the words based on their start and end word indices.

    Args:
        original_sentence (str): The student's original sentence.
        cefrj_annotation (dict): A Python dictionary containing CEFRJ annotation details
                                 with the following nested structure:
                                 {
                                     pattern_id (int): [
                                             {
                                                 "CEFR": str,
                                                 "eng_grammatical_pattern": str,
                                                 "explanation": str,
                                                 "start_word_index": int,
                                                 "end_word_index": int,
                                                 "actual_string": str, 
                                                 
                                             },
                                             ...
                                         ]
                                     },
                                     ...
                                 }

    Returns:
        pd.DataFrame: A Pandas DataFrame with columns:
                      'word_id', 'word', 'pattern_id', 'explanation', 'actual_phrase'.
    """
    # 1. Tokenize the original sentence into words
    # A simple split() is used here. For more robust tokenization (handling punctuation,
    # contractions, etc.), consider using libraries like NLTK or spaCy.
    words = original_sentence.split()
    j = len(words)
    
    # 2. Create the initial DataFrame with word_id and word
    # Initialize pattern_id, expression, and actual_phrase columns with None
    # These will be filled in based on the CEFRJ_annotation.
    df = pd.DataFrame({
        'word_id': pd.Series(range(len(words)), dtype='Int64'),
        'word': words,
        'CEFRLevel': None,
        'CEFRJ_id': None,
        'grammatical_item': None,
        'grammatical_category': None,
        'actual_phrase': None
    })
    
    # 3. Process the CEFRJ_annotation and map details to the DataFrame
    pattern_assignment_status = {i: True for i in range(j)}
    for pattern_id, pattern_list in cefrj_annotation.items():
        # pattern_data_by_explanation is a list of dictionary
        for pattern_info in pattern_list:
            start_index = pattern_info['start_word_index']

            # NOTE: one word may be aligned to multiple patterns 
            # (if yes, we will add a new row with the same word-id)
            assignment_status = pattern_assignment_status[start_index]
            if assignment_status: 
                current_index = start_index
                pattern_assignment_status[start_index] = False
            else:
                current_index = j
                j += 1
            df.loc[current_index, 'word_id'] = int(start_index)
            df.loc[current_index, 'CEFRLevel'] = pattern_info['CEFR']
            df.loc[current_index, 'grammatical_category'] = pattern_info['grammatical_category']
            df.loc[current_index, 'CEFRJ_id'] = pattern_id
            df.loc[current_index, 'grammatical_item'] = pattern_info['explanation']
            df.loc[current_index, 'grammatical_category'] = pattern_info['grammatical_category']
            df.loc[current_index, 'actual_phrase'] = pattern_info['actual_string']

    return df

def convert_data_to_dataframe(sentence, cefr_annotation):
    df_cefr = create_annotated_dataframe(sentence, cefr_annotation)
    df_cefr = df_cefr.sort_values(by='word_id')
    df_cefr = df_cefr.map(highlight_na)
    return df_cefr
