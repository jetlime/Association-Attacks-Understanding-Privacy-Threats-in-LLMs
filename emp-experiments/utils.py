from pickle import load

def load_pickle(filename):
    with open(filename, "rb") as pickle_handler:
        results = load(pickle_handler)
    return results