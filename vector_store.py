
import faiss
import numpy as np


def create_faiss_index(dimension=3072):

    index = faiss.IndexFlatL2(dimension)

    return index
