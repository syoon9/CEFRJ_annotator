import os
import configparser
import find_pattern
import write
import spacy
import process_text
import pandas as pd
import analyze_freq
import numpy as np

nlp = spacy.load("en_core_web_sm")

def load_config(config_path):
    config = configparser.ConfigParser()
    config.read(config_path)
    regex_file = config["Paths"]["regex_file"]
    tree_tagger_cmd = config["Paths"]["tree_tagger_cmd"]
    return regex_file, tree_tagger_cmd

def run_one(config, sentence):
    regex_file, tree_tagger_cmd = load_config(config_path)
    regexes = find_pattern.load_regex_patterns(regex_file)
    processed_sentence = process_text.get_token_from_text(sentence, nlp)
    tagged_sentence = process_text.run_text_procesesor(processed_sentence, tree_tagger_cmd)
    annotated_data = find_pattern.get_pattern_and_span(processed_sentence, tagged_sentence, regexes)
    df = write.convert_data_to_dataframe(processed_sentence, annotated_data)
    return df

def run_multiple(config_path, input_text):
    regex_file, tree_tagger_cmd = load_config(config_path)
    regexes = find_pattern.load_regex_patterns(regex_file)
    sentences = [str(s) for s in nlp(input_text).sents]
    num_sentences = len(sentences)
    all_sentences = {}

    for sent_id, sentence in enumerate(sentences):
        processed_sentence = process_text.get_token_from_text(sentence, nlp)
        tagged_sentence = process_text.run_text_procesesor(processed_sentence, tree_tagger_cmd)
        annotated_data = find_pattern.get_pattern_and_span(processed_sentence, tagged_sentence, regexes)
        df = write.convert_data_to_dataframe(processed_sentence, annotated_data)
        all_sentences[sent_id] = df
        df['sent_id'] = sent_id

    analyze_freq.concat_sentences(all_sentences)
    all_df,  analysis_by_categories = analyze_freq.analyze_one(all_sentences)
    all_df['category'] = 'ALL'
    return all_df, analysis_by_categories

if __name__ == '__main__':
    import sys
   
    config_path = sys.argv[1]
    input_text = sys.argv[2]
    config = configparser.ConfigParser()
    config.read(config_path)
    mode = config["Analysis"]["unit"]

    if 'sentence' in mode: 
        df = run_one(config_path, input_text)
        output = df.to_json()
    else:
        all_df,  category_analysis_df = run_multiple(config_path, input_text)
        output = all_df.to_json()
    print(output)
