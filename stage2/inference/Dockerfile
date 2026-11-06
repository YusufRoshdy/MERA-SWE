ARG VLLM_VERSION=0.31.0
FROM vllm/vllm-openai:v${VLLM_VERSION}

ENV FLASHINFER_CUDA_ARCH_LIST=12.0a \
    HF_HOME=/opt/huggingface

# Bake the model weights into the image so the runtime does not download them.
# NOTE: meta-models repos are geo-blocked on some networks; this image must be
# built on a host that can reach huggingface.co (the 403 is IP-based, HF_TOKEN
# does not help).
RUN python3 -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='meta-models/Muse-Glimmer-30B', local_dir='/models/Muse-Glimmer-30B')"

ENV HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1

EXPOSE 8000

ENTRYPOINT ["vllm", "serve"]
CMD ["/models/Muse-Glimmer-30B", "--host", "0.0.0.0", "--port", "8000", "--api-key", "dummy", "--attention-backend", "flashinfer", "--block-size", "256", "--enable-prefix-caching", "--enable-prompt-tokens-details", "--kv-cache-dtype", "fp8", "--max-model-len", "131072", "--max-num-seqs", "512", "--reasoning-parser", "muse_glimmer", "--enable-auto-tool-choice", "--tool-call-parser", "muse_glimmer", "--served-model-name", "muse-glimmer-30b", "--data-parallel-size", "3", "--trust-remote-code"]
