#code taken from: https://medium.com/thoughts-on-machine-learning/building-knowledge-graphs-with-spacy-networkx-and-matplotlib-a-glimpse-into-semantic-role-e49c9dbe26b4
#accessed on: 2/5/26
#Original author: FS Nzdomga
#
#Changelog
#  -  imported text from a file (TODO)
#  -  Add wordnet to further classify parts of speech
#  _  New function to test if a

import spacy
import networkx as nx
import matplotlib.pyplot as plt
from spacy_wordnet.wordnet_annotator import WordnetAnnotator

# Initialize spaCy model
nlp = spacy.load("en_core_web_lg")
nlp.add_pipe( "spacy_wordnet",after = "tagger")

def is_action_verb(token):
    #print(token)
    #print(token.pos_)
    #print(token._.wordnet.synsets())
    #print(token._.wordnet.lemmas())
    #print(token._.wordnet.synsets()[0].lemma_names())
    if token.pos_ == "VERB":
        synsets = token._.wordnet.synsets()
        if not synsets:
            return False
        for synset in synsets:
            if synset.lexname() == 'verb.motion':
                lemmas = [lemma.name() for lemma in synset.lemmas()]
                print(token)
                print(lemmas)
                if 'travel' in lemmas:
                    return 'go'
                else:
                    return True
    return False

# Define the function for simple Semantic Role Labeling (SRL)
def simple_srl(sentence):
    subjects = []
    verbs = []
    objects = []
    indirect_objects = []

    for token in sentence:
        if "subj" in token.dep_:
            subjects.append(token.text)
        if "VERB" in token.pos_:
            if type(action) ==str:
                verbs.append(action)
            elif action:
                verbs.append(token.lemma_)
            #if is_action_verb(token):
                #verbs.append(token.text)
        if "obj" in token.dep_:
            objects.append(token.text)
        if "dative" in token.dep_:
            indirect_objects.append(token.text)

    return {
        'subjects': subjects,
        'verbs': verbs,
        'objects': objects,
        'indirect_objects': indirect_objects
    }

def build_and_plot_knowledge_graph_matplotlib(srl_results):
    G = nx.DiGraph()

    for result in srl_results:
        subjects = result['subjects']
        verbs = result['verbs']
        objects = result['objects']
        indirect_objects = result['indirect_objects']

        for subject in subjects:
            for verb in verbs:
                for obj in objects:
                    G.add_edge(subject, obj, label=verb)
                for ind_obj in indirect_objects:
                    G.add_edge(subject, ind_obj, label=verb)

    alice_descendants = list(G.successors('Alice'))
    subgraph_nodes = ["Alice"] + alice_descendants
    H = G.subgraph(subgraph_nodes).copy()

    pos = nx.spring_layout(H, seed=42)

    # Draw nodes and edges
    nx.draw(H, pos, with_labels=True, node_color="skyblue", node_size=200, font_size=12, font_color="black",
            font_weight="bold", arrows=True)

    # Draw edge labels
    edge_labels = nx.get_edge_attributes(H, 'label')
    nx.draw_networkx_edge_labels(H, pos, edge_labels=edge_labels)

    # Show plot
    plt.show()

def load_text(file_path):
    with open(file_path, 'r', encoding="utf-8") as f:
        text = f.read()
    return text

text = load_text('alice.txt')
#text = load_text("ALICE.txt")

# Process each sentence and extract SRL results
srl_results = []
doc = nlp(text)
for sent in doc.sents:
    result = simple_srl(sent)
    srl_results.append(result)

# Build and plot the knowledge graph with matplotlib
#build_and_plot_knowledge_graph_matplotlib(srl_results)

def query_graph(srl_results, subject_node, verb_edge):
    G = nx.DiGraph()
    for result in srl_results:
        subjects = result['subjects']
        verbs = result['verbs']
        objects = result['objects']
        indirect_objects = result['indirect_objects']

    for subject in subjects:
        for verb in verbs:
            for obj in objects:
                G.add_edge(subject, obj, label=verb)
            for ind_obj in indirect_objects:
                G.add_edge(subject, ind_obj, label=verb)
    answer = []
    edges = G.out_edges(subject_node)
    for u, v in edges:
        if G[u][v].get("label")==verb_edge:
            answer.append(v)
    return answer

query = "Where did Rabbit go?"
for token in nlp(query):
    result = is_action_verb(token)
    if result =="go":
        print(query_graph(srl_results, "Rabbit", result))
        break
    elif result =="say":
        print(query_graph(srl_results, "Rabbit", result))
        break

