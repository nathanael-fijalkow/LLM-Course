"""Exercise 3: a tiny CLIP, from patches to zero-shot classification."""
import torch
import torch.nn as nn
import torch.nn.functional as F

COLORS = ["red", "green", "blue"]
PLACES = ["top left", "top right", "bottom left", "bottom right"]
WORDS = ["a", "picture", "of", "square", "there", "is", "one", "red", "green", "blue",
         "top", "bottom", "left", "right", "at", "the"]
TEMPLATES = ["a {color} square at the {place}", "there is a {color} square {place}",
             "a picture of a {color} square {place}"]


def patchify(images, patch_size):
    """Cut images (B, C, H, W) into non-overlapping patches.

    Returns (B, number of patches, C * patch_size * patch_size). Patches are numbered row by row, and each
    one is flattened in the order channel, row, column.
    """
    raise NotImplementedError("patchify")


def clip_loss(image_emb, text_emb, log_scale):
    """Symmetric contrastive loss; row i of each matrix is a matching pair.

    The logits are the cosine similarities multiplied by exp(log_scale). The loss is the average of two
    cross-entropies: each image picks its text, and each text picks its image.
    """
    raise NotImplementedError("clip_loss")


def zero_shot(image_emb, prompt_emb):
    """Classify images with prompt ensembling.

    image_emb: (B, d). prompt_emb: (classes, templates, d). Normalize every prompt embedding, average
    over the templates, normalize the average; return for each image the class of highest cosine similarity.
    """
    raise NotImplementedError("zero_shot")


def recall_at_k(image_emb, text_emb, k):
    """Fraction of images whose own text (same row) is among the k texts of highest cosine similarity."""
    raise NotImplementedError("recall_at_k")


# ---------------------------------------------------------------- data, model, training (given)
def tokenize(text, length=8):
    ids = [WORDS.index(w) + 1 for w in text.split()]               # 0 is padding
    return ids + [0] * (length - len(ids))


def make_batch(n, generator):
    """Noisy 8x8 RGB images with one colored 4x4 square, their captions, and their class."""
    color = torch.randint(len(COLORS), (n,), generator=generator)
    place = torch.randint(len(PLACES), (n,), generator=generator)
    template = torch.randint(len(TEMPLATES), (n,), generator=generator)
    images = 0.3 * torch.rand(n, 3, 8, 8, generator=generator)
    captions = []
    for i in range(n):
        row, col = divmod(place[i].item(), 2)
        images[i, color[i], 4 * row:4 * row + 4, 4 * col:4 * col + 4] += 0.7
        captions.append(tokenize(TEMPLATES[template[i]].format(color=COLORS[color[i]], place=PLACES[place[i]])))
    return images, torch.tensor(captions), color * len(PLACES) + place


def class_prompts():
    return torch.tensor([[tokenize(t.format(color=c, place=p)) for t in TEMPLATES]
                         for c in COLORS for p in PLACES])          # (12, 3, length)


class TinyCLIP(nn.Module):
    def __init__(self, d=32):
        super().__init__()
        self.patch = nn.Linear(3 * 4 * 4, d)
        self.position = nn.Parameter(0.1 * torch.randn(4, d))
        self.image_mlp = nn.Sequential(nn.GELU(), nn.Linear(d, d))
        self.word = nn.Embedding(len(WORDS) + 1, d, padding_idx=0)
        self.text_mlp = nn.Sequential(nn.Linear(d, d), nn.GELU(), nn.Linear(d, d))
        self.log_scale = nn.Parameter(torch.tensor(1 / 0.07).log())

    def encode_image(self, images):
        return self.image_mlp(self.patch(patchify(images, 4)) + self.position).mean(1)

    def encode_text(self, ids):
        words = (ids > 0).unsqueeze(-1)
        return self.text_mlp((self.word(ids) * words).sum(1) / words.sum(1))


def train(steps=300, batch=64, seed=0):
    torch.manual_seed(seed)
    generator = torch.Generator().manual_seed(seed)
    model = TinyCLIP()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-2)
    for _ in range(steps):
        images, captions, _ = make_batch(batch, generator)
        loss = clip_loss(model.encode_image(images), model.encode_text(captions), model.log_scale)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    return model


@torch.no_grad()
def evaluate(model, n=500, seed=1):
    images, captions, labels = make_batch(n, torch.Generator().manual_seed(seed))
    prompts = class_prompts()
    prompt_emb = model.encode_text(prompts.flatten(0, 1)).reshape(*prompts.shape[:2], -1)
    image_emb = model.encode_image(images)
    accuracy = (zero_shot(image_emb, prompt_emb) == labels).float().mean().item()
    return accuracy, recall_at_k(image_emb[:12], model.encode_text(captions[:12]), 3)


if __name__ == "__main__":
    accuracy, recall = evaluate(train())
    print(f"zero-shot accuracy over {len(COLORS) * len(PLACES)} classes: {accuracy:.2f}; recall@3: {recall:.2f}")
