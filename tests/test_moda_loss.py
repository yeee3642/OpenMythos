import torch
import torch.nn.functional as F

from open_mythos.moda import MoDAConfig, MoDAModel


def test_loss_accepts_shifted_batch_views():
    cfg = MoDAConfig(
        vocab_size=16,
        d_model=8,
        n_layers=1,
        n_heads_q=2,
        n_heads_kv=1,
        head_dim=4,
        max_seq_len=4,
        n_shared_experts=1,
        n_routed_experts=2,
        n_activated_experts=1,
        expert_hidden_dim=8,
        moe_balance_alpha=0.0,
    )
    model = MoDAModel(cfg)
    tokens = torch.tensor([[1, 2, 3, 4, 5], [6, 7, 8, 9, -100]])
    inputs, labels = tokens[:, :-1], tokens[:, 1:]
    assert not labels.is_contiguous()

    logits, loss = model(inputs, labels)
    expected = F.cross_entropy(logits.transpose(1, 2), labels, ignore_index=-100)
    torch.testing.assert_close(loss, expected)
    loss.backward()
    assert torch.isfinite(model.embed.weight.grad).all()
