"""Make the small speech model from the downloaded one: the same network, with most weights in 8 bits instead of 32.

It runs on ONNX Runtime, so PyTorch is not needed. The network is wav2vec 2.0 with layer norm before each block, written out here
with ONNX operations. Weights use 7 of the 8 bits, because processors without VNNI overflow on the last one.
"""
import json
import struct

import numpy as np

from .config import MODELS
from .progress import report

NAME = "small-1.onnx"  # change the number when this file changes the result
LAYERS, SIZE, HEADS = 24, 1024, 16
CONVS = ((10, 5), (3, 2), (3, 2), (3, 2), (3, 2), (2, 2), (2, 2))  # width, step


def bits(weight):
    """A layer's weights as whole numbers, and the size of one step in each column"""
    m = weight.T
    scale = np.maximum(np.abs(m).max(0), 1e-12) / 64
    return np.clip(np.round(m / scale), -64, 64).astype(np.int8), scale.astype(np.float32)


def weights(source):
    """name -> array, or its `bits` for a layer. Reads a safetensors file from start to end, so it can come straight from a download."""
    head = json.loads(source.read(struct.unpack("<Q", source.read(8))[0]))
    head.pop("__metadata__", None)
    out, at = {}, 0
    for name, v in sorted(head.items(), key=lambda kv: kv[1]["data_offsets"]):
        start, end = v["data_offsets"]
        assert start == at and v["dtype"] == "F32", name
        x, at = np.frombuffer(source.read(end - start), "<f4").reshape(v["shape"]), end
        out[name.removeprefix("wav2vec2.")] = bits(x) if name.endswith(".weight") and x.ndim == 2 else x
    return out


def make(source, check=lambda: None):
    """`source` is the open safetensors file. `check` runs when all of it was read, before anything is written."""
    import onnx
    from onnx import TensorProto, helper, numpy_helper
    w = weights(source)
    check()
    nodes, consts = [], []

    def const(name, value):
        consts.append(numpy_helper.from_array(np.ascontiguousarray(value), name))
        return name

    def op(kind, *inputs, outputs=1, **attrs):
        out = [f"n{len(nodes)}.{i}" for i in range(outputs)]
        nodes.append(helper.make_node(kind, list(inputs), out, **attrs))
        return out[0] if outputs == 1 else out

    def norm(x, name):
        return op("LayerNormalization", x, const(f"{name}.w", w[f"{name}.weight"]), const(f"{name}.b", w[f"{name}.bias"]), axis=-1, epsilon=1e-5)

    def linear(x, name):
        q8, scale = w[f"{name}.weight"]
        q, step, zero = op("DynamicQuantizeLinear", x, outputs=3)
        y = op("Cast", op("MatMulInteger", q, const(f"{name}.q", q8), zero), to=TensorProto.FLOAT)
        y = op("Mul", y, op("Mul", step, const(f"{name}.s", scale)))
        return op("Add", y, const(f"{name}.b", w[f"{name}.bias"]))

    x = op("Unsqueeze", "x", const("one", np.array([1], np.int64)))
    for i, (width, step) in enumerate(CONVS):
        name = f"feature_extractor.conv_layers.{i}"
        x = op("Conv", x, const(f"{name}.conv.w", w[f"{name}.conv.weight"]), const(f"{name}.conv.b", w[f"{name}.conv.bias"]), kernel_shape=[width], strides=[step])
        x = op("Transpose", x, perm=[0, 2, 1])
        x = op("Gelu", op("Transpose", norm(x, f"{name}.layer_norm"), perm=[0, 2, 1]))
    x = linear(norm(op("Transpose", x, perm=[0, 2, 1]), "feature_projection.layer_norm"), "feature_projection.projection")

    g, v = (np.array(w[f"encoder.pos_conv_embed.conv.parametrizations.weight.original{i}"]) for i in (0, 1))
    kernel = v * g / np.sqrt((v ** 2).sum((0, 1), keepdims=True))
    # 128 wide with 64 before and 63 after: the original pads 64 on both sides and drops the last
    p = op("Conv", op("Transpose", x, perm=[0, 2, 1]), const("pos.w", kernel), const("pos.b", w["encoder.pos_conv_embed.conv.bias"]),
           kernel_shape=[128], pads=[64, 63], group=16)
    x = op("Add", x, op("Transpose", op("Gelu", p), perm=[0, 2, 1]))

    split, joined = const("split", np.array([0, -1, HEADS, SIZE // HEADS], np.int64)), const("joined", np.array([0, -1, SIZE], np.int64))
    root = const("root", np.float32((SIZE // HEADS) ** -0.5))
    for i in range(LAYERS):
        name = f"encoder.layers.{i}"
        y = norm(x, f"{name}.layer_norm")
        q = op("Transpose", op("Reshape", linear(y, f"{name}.attention.q_proj"), split), perm=[0, 2, 1, 3])
        k = op("Transpose", op("Reshape", linear(y, f"{name}.attention.k_proj"), split), perm=[0, 2, 3, 1])
        u = op("Transpose", op("Reshape", linear(y, f"{name}.attention.v_proj"), split), perm=[0, 2, 1, 3])
        a = op("MatMul", op("Softmax", op("Mul", op("MatMul", q, k), root), axis=-1), u)
        x = op("Add", x, linear(op("Reshape", op("Transpose", a, perm=[0, 2, 1, 3]), joined), f"{name}.attention.out_proj"))
        y = op("Gelu", linear(norm(x, f"{name}.final_layer_norm"), f"{name}.feed_forward.intermediate_dense"))
        x = op("Add", x, linear(y, f"{name}.feed_forward.output_dense"))
        report("model", i + 1, LAYERS + 1)
    y = linear(norm(x, "encoder.layer_norm"), "lm_head")
    nodes[-1].output[0] = "y"
    graph = helper.make_graph(nodes, "speech", [helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, "samples"])],
                              [helper.make_tensor_value_info("y", TensorProto.FLOAT, [1, "frames", len(w["lm_head.bias"])])], consts)
    m = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 20)], ir_version=10)
    part = MODELS / (NAME + ".part")
    onnx.save(m, part)
    part.replace(MODELS / NAME)
    report("model", 1)
