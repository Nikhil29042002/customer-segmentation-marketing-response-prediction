import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from .config import FIG

sns.set_theme(
    style="whitegrid", palette=["#087f83", "#163458", "#d77830", "#6397c4", "#9260a0"]
)


def save(name: str, title: str) -> None:
    ax = plt.gca()
    ax.set_title(title, loc="left", weight="bold", color="#163458", pad=14)
    plt.tight_layout()
    plt.savefig(FIG / (name + ".png"), dpi=175, bbox_inches="tight")
    plt.close()
