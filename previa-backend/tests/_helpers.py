from functools import lru_cache

from previa.pipeline import run


@lru_cache(maxsize=1)
def result():
    return run()


def row(cid: str):
    return result().df.set_index("customer_id").loc[cid]
