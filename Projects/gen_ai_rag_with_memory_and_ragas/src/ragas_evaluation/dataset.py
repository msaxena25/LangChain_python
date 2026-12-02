evaluation_dataset = [
    {
        "question": "What is the main idea proposed in article Attention Is All You Need?",
        "ground_truth": """The main idea proposed in the article Attention Is All You Need is a new, simple network architecture called the Transformer, which is based solely on attention mechanisms and eliminates recurrence and convolutions entirely.
        Unlike traditional sequence transduction models that rely on complex recurrent or convolutional neural networks, the Transformer uses self-attention to draw global dependencies between input and output. This allows for significantly more parallelization, reduces training time, and achieves superior translation quality."""
    },
    {
        "question": "Can you explain how the training data and optimizer were configured for the models?",
        "ground_truth": r"""The training data was set up using two WMT 2014 datasets: English-German with about 4.5 million sentence pairs using a ~37,000-token byte-pair encoding vocabulary, and English-French with 36 million sentences using a 32,000-word-piece vocabulary. Sentence pairs were batched by approximate sequence length, with each batch holding roughly 25,000 source tokens and 25,000 target tokens.For the optimizer, the models used Adam with $\beta_1 = 0.9$, $\beta_2 = 0.98$, and $\epsilon = 10^{-9}$. The learning rate increased linearly during the first 4,000 warmup steps and then decreased proportionally to the inverse square root of the step number."""
    },
    {
        "question": "What is Attention mechanism? What are all type of attention mechanism?",
        "ground_truth": """Based on the provided paper, an attention function maps a query and a set of key-value pairs to an output, where the query, keys, values, and output are all vectors. The output is computed as a weighted sum of the values, with the weight assigned to each value determined by a compatibility function of the query with the corresponding key.
        The document describes the following types and applications of attention mechanisms:
        Scaled Dot-Product Attention
        Dot-Product (Multiplicative) Attention
        Additive Attention
        Multi-Head Attention
        Self-Attention (Intra-Attention)
        Encoder-Decoder Attention
        Restricted Self-Attention
        """
    },
    {
        "question": "What does the acronym BERT stand for, and what are the two main steps in its framework?",
        "ground_truth": """BERT stands for Bidirectional Encoder Representations from Transformers.
        There are two main steps in its framework:
        Pre-training: The model is trained on unlabeled data over different pre-training tasks (Masked Language Model and Next Sentence Prediction).
        Fine-tuning: The BERT model is first initialized with the pre-trained parameters, and all of the parameters are fine-tuned using labeled data from the downstream tasks.
"""
    },
    {
        "question": "Explain BERT's pre-training architecture in Simple way?",
        "ground_truth": r"""BERT’s pre-training architecture is built on a multi-layer bidirectional Transformer encoder. Unlike older models that read text only from left-to-right or right-to-left, BERT reads the entire sequence of words at once, allowing every word to pay attention to both its left and right context simultaneously across all layers.
        The core architecture is defined by three main parameters: the number of layers ($L$), which represents the stacked Transformer blocks; the hidden size ($H$), which sets the dimension of the hidden vectors used as the mathematical representation for each word; and the number of self-attention heads ($A$), which determines how many attention mechanisms run in parallel to capture different types of relationships between words.
        """
    },
    {
        "question": "Explain Roberta apprach?",
        "ground_truth": """RoBERTa (Robustly Optimized BERT Approach) is an improved pretraining recipe for BERT that maintains the exact same model architecture and masked language modeling objective, while modifying key training choices to fix BERT's undertraining.
        Based on the document, the RoBERTa approach consists of the following modifications:
        Training longer with larger batches and more data,Removing the Next Sentence Prediction (NSP) objective, Training on longer sequences, Dynamic masking, Larger Byte-Pair Encoding (BPE) vocabulary.
        """
    },
    {
        "question": "What is difference between character-level BPE and byte-level BPE?",
        "ground_truth": r"""Difference Between Character-Level BPE and Byte-Level BPE
        Base Subword Units: Character-level BPE (used in the original BERT) builds its subword vocabulary using Unicode characters as the base units, whereas byte-level BPE (introduced by Radford et al., 2019) uses bytes as the base units.
        Preprocessing Requirements: Character-level BPE requires preprocessing input text with heuristic tokenization rules before learning the vocabulary. Byte-level BPE requires no additional preprocessing or tokenization of the input.
        Vocabulary Size & Parameters (in BERT vs. RoBERTa): Original BERT uses a 30K character-level BPE vocabulary, while RoBERTa uses a larger 50K byte-level BPE vocabulary.
        """
    },
    {
        "question": "What is the text-to-text framework in T5? Based on document, what are the exact input prefixes and corresponding target outputs shown for the four example tasks?",
        "ground_truth": r"""The text-to-text framework in T5 ("Text-to-Text Transfer Transformer") treats every text processing problem—including translation, question answering, summarization, and classification—as taking text as input and producing new text as output. By adding a task-specific text prefix to the input sequence, the framework allows the exact same model, loss function, objective, training procedure, and decoding process to be used across all diverse tasks.
        Based on Figure 1 of the document, here are the exact input prefixes (with example inputs) and corresponding target outputs for the four shown tasks:
        Translation:
        Input: "translate English to German: That is good."
        Target Output: "Das ist gut."

        Sentence Acceptability Classification (CoLA):
        Input: "cola sentence: The course is jumping well."
        Target Output: "not acceptable"

        Sentence Similarity (STS-B):
        Input: "stsb sentence1: The rhino grazed on the grass. sentence2: A rhino is grazing in a field."
        Target Output: "3.8"

        Summarization:
        Input: "summarize: state authorities dispatched emergency crews tuesday to survey the damage after an onslaught of severe weather in mississippi..."
        Target Output: "six people hospitalized after a storm in attala county."
        """
    },
    {
        "question": "what are the two alternative fine-tuning methods tested instead of updating all model parameters?",
        "ground_truth": r"""Based on Section 3.5.1 ("Fine-Tuning Methods") of the document, the two alternative fine-tuning methods tested instead of updating all model parameters are:
        Adapter layers: Additional dense-ReLU-dense feed-forward blocks are inserted after each preexisting feed-forward network in every block of the Transformer. During fine-tuning, only the parameters of these newly added adapter layers and the layer normalization parameters are updated, while the rest of the original model remains fixed.
        Gradual unfreezing: More and more of the model's parameters are progressively unfrozen and fine-tuned over time during training, starting from the final layer and gradually unfreezing earlier layers after a set number of updates."""
    },
    {
        "question": "What are 5 character manipulation tasks?",
        "ground_truth": r"""Based on Section 3.9.2 (Word Scrambling and Manipulation Tasks) of the provided document, the 5 character manipulation tasks are:
        Cycle letters in word (CL): Recovering the original word after its letters have been cycled (e.g., lyinevitab → inevitably).
        Anagrams of all but first and last characters (A1): Recovering the original word when every letter except the first and last has been randomly scrambled (e.g., criroptuon → corruption).
        Anagrams of all but first and last 2 characters (A2): Recovering the original word when every letter except the first two and last two has been randomly scrambled (e.g., opoepnnt → opponent).
        Random insertion in word (RI): Recovering the original word after random punctuation or space characters have been inserted between each letter (e.g., s.u!c/c!e.s s i/o/n → succession).
        Reversed words (RW): Recovering the original word when it is spelled backwards (e.g., stcejbo → objects)."""
    }
]