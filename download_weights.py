"""Script to download all Whisper model weights to the weights/ folder."""
import hashlib
import os
import sys
import urllib.request

# All unique model URLs (excluding aliases like "large" -> "large-v3" and "turbo" -> "large-v3-turbo")
MODELS = {
    "tiny.en": "https://openaipublic.azureedge.net/main/whisper/models/d3dd57d32accea0b295c96e26691aa14d8822fac7d9d27d5dc00b4ca2826dd03/tiny.en.pt",
    "tiny": "https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22b9/tiny.pt",
    "base.en": "https://openaipublic.azureedge.net/main/whisper/models/25a8566e1d0c1e2231d1c762132cd20e0f96a85d16145c3a00adf5d1ac670ead/base.en.pt",
    "base": "https://openaipublic.azureedge.net/main/whisper/models/ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e/base.pt",
    "small.en": "https://openaipublic.azureedge.net/main/whisper/models/f953ad0fd29cacd07d5a9eda5624af0f6bcf2258be67c92b79389873d91e0872/small.en.pt",
    "small": "https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt",
    "medium.en": "https://openaipublic.azureedge.net/main/whisper/models/d7440d1dc186f76616474e0ff0b3b6b879abc9d1a4926b7adfa41db2d497ab4f/medium.en.pt",
    "medium": "https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt",
    "large-v1": "https://openaipublic.azureedge.net/main/whisper/models/e4b87e7e0bf463eb8e6956e646f1e277e901512310def2c24bf0e11bd3c28e9a/large-v1.pt",
    "large-v2": "https://openaipublic.azureedge.net/main/whisper/models/81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524/large-v2.pt",
    "large-v3": "https://openaipublic.azureedge.net/main/whisper/models/e5b1a55b89c1367dacf97e3e19bfd829a01529dbfdeefa8caeb59b3f1b81dadb/large-v3.pt",
    "large-v3-turbo": "https://openaipublic.azureedge.net/main/whisper/models/aff26ae408abcba5fbf8813c21e62b0941638c5f6eebfb145be0c9839262a19a/large-v3-turbo.pt",
}


def format_size(size_bytes):
    """Format bytes to human readable size."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def download_model(name: str, url: str, root: str) -> None:
    os.makedirs(root, exist_ok=True)
    
    expected_sha256 = url.split("/")[-2]
    download_target = os.path.join(root, f"{name}.pt")
    
    if os.path.isfile(download_target):
        with open(download_target, "rb") as f:
            model_bytes = f.read()
        if hashlib.sha256(model_bytes).hexdigest() == expected_sha256:
            print(f"[OK] {name} already downloaded and verified")
            return
        else:
            print(f"[!] {name} exists but checksum mismatch, re-downloading...")
    
    print(f"Downloading {name}...")
    
    with urllib.request.urlopen(url) as source:
        total_size = int(source.info().get("Content-Length", 0))
        downloaded = 0
        
        with open(download_target, "wb") as output:
            while True:
                buffer = source.read(65536)  # 64KB chunks
                if not buffer:
                    break
                output.write(buffer)
                downloaded += len(buffer)
                
                # Print progress
                if total_size > 0:
                    percent = (downloaded / total_size) * 100
                    print(f"\r  {format_size(downloaded)} / {format_size(total_size)} ({percent:.1f}%)", end="", flush=True)
        
        print()  # New line after progress
    
    # Verify checksum
    print(f"  Verifying checksum...", end=" ", flush=True)
    with open(download_target, "rb") as f:
        model_bytes = f.read()
    if hashlib.sha256(model_bytes).hexdigest() != expected_sha256:
        os.remove(download_target)
        print("FAILED!")
        raise RuntimeError(f"Downloaded {name} but SHA256 checksum doesn't match!")
    
    print(f"OK")
    print(f"[OK] {name} downloaded and verified")


def main():
    weights_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weights")
    
    print(f"Downloading all Whisper models to: {weights_dir}")
    print(f"Total models to download: {len(MODELS)}")
    print("-" * 60)
    
    for i, (name, url) in enumerate(MODELS.items(), 1):
        print(f"\n[{i}/{len(MODELS)}] {name}")
        try:
            download_model(name, url, weights_dir)
        except Exception as e:
            print(f"[FAIL] Failed to download {name}: {e}")
    
    print("-" * 60)
    print("Download complete!")
    
    # List downloaded files
    print("\nDownloaded files:")
    if os.path.exists(weights_dir):
        for f in sorted(os.listdir(weights_dir)):
            filepath = os.path.join(weights_dir, f)
            if os.path.isfile(filepath):
                size = os.path.getsize(filepath)
                print(f"  {f}: {format_size(size)}")


if __name__ == "__main__":
    main()
