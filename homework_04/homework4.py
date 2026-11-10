from datetime import datetime

class Storage:

    def save(self, key, data):
        raise NotImplementedError("Наследник должен реализовать save")

    def read(self, key):
        raise NotImplementedError("Наследник должен реализовать read")

    def delete(self, key):
        raise NotImplementedError("Наследник должен реализовать delete")

    def exists(self, key):
        raise NotImplementedError("Наследник должен реализовать exists")

    def get_url(self, key):
        raise NotImplementedError("Наследник должен реализовать get_url")

class LocalStorage(Storage):

    def __init__(self, base_dir="/data"):
        self.base_dir = base_dir

    def save(self, key, data):
        print(f"[local] пишем {self.base_dir}/{key} ({len(data)} байт)")

    def read(self, key):
        print(f"[local] читаем {self.base_dir}/{key}")
        return b""

    def delete(self, key):
        print(f"[local] удаляем {self.base_dir}/{key}")

    def exists(self, key):
        return True

    def get_url(self, key):
        return f"file://{self.base_dir}/{key}"


class S3Storage(Storage):

    def __init__(self, bucket, region="us-east-1"):
        self.bucket = bucket
        self.region = region

    def save(self, key, data):
        print(f"[s3] put s3://{self.bucket}/{key} ({len(data)} байт)")

    def read(self, key):
        print(f"[s3] get s3://{self.bucket}/{key}")
        return b""

    def delete(self, key):
        print(f"[s3] delete s3://{self.bucket}/{key}")

    def exists(self, key):
        return True

    def get_url(self, key):
        return f"https://{self.bucket}.s3.{self.region}.amazonaws.com/{key}"


class RemoteStorage(Storage):

    def __init__(self, host, user):
        self.host = host
        self.user = user

    def save(self, key, data):
        print(f"[ssh] scp → {self.user}@{self.host}:{key}")

    def read(self, key):
        print(f"[ssh] читаем {self.user}@{self.host}:{key}")
        return b""

    def delete(self, key):
        print(f"[ssh] rm {self.user}@{self.host}:{key}")

    def exists(self, key):
        return True

    def get_url(self, key):
        return f"ssh://{self.user}@{self.host}/{key}"


class CloudStorage(Storage):

    def __init__(self, provider, token):
        self.provider = provider
        self.token = token

    def save(self, key, data):
        print(f"[{self.provider}] upload {key}")

    def read(self, key):
        print(f"[{self.provider}] download {key}")
        return b""

    def delete(self, key):
        print(f"[{self.provider}] delete {key}")

    def exists(self, key):
        return True

    def get_url(self, key):
        return f"https://{self.provider}.com/file/{key}"

class MediaFile:

    def __init__(self, file_id, name, path, size, owner, storage=None):
        self.file_id = file_id
        self.name = name
        self.path = path                 # ключ внутри хранилища
        self.size = size
        self.owner = owner
        self.storage = storage or LocalStorage()   # обычный атрибут
        self.media_type = "unknown"
        self.created_at = datetime.now()

    def get_url(self):
        return self.storage.get_url(self.path)

    def get_extension(self):
        return self.path.rsplit(".", 1)[-1].lower()

    def get_size_mb(self):
        return round(self.size / (1024 * 1024), 2)

    def extract_features(self):
        raise NotImplementedError("Наследник должен реализовать extract_features")

    def convert(self, target_format):
        raise NotImplementedError("Наследник должен реализовать convert")

    def _read_bytes(self):
        return b"fake-content"

    def save(self):
        data = self._read_bytes()
        self.storage.save(self.path, data)

    def delete(self):
        self.storage.delete(self.path)

    def update(self, **fields):
        if "owner" in fields and not fields["owner"]:
            raise ValueError("У владельца должно быть имя")
        for key, value in fields.items():
            setattr(self, key, value)
        print(f"Обновили {self.name}: {fields}")

    def info(self):
        return (
            f"{self.media_type}: {self.name} "
            f"({self.get_extension()}, {self.get_size_mb()} МБ), "
            f"владелец {self.owner}, url={self.get_url()}"
        )

class AudioFile(MediaFile):

    def __init__(self, file_id, name, path, size, owner,
                 duration=0.0, bitrate=128, storage=None):
        super().__init__(file_id, name, path, size, owner, storage)
        self.media_type = "audio"           # просто перезаписали атрибут
        self.duration = duration
        self.bitrate = bitrate

    def extract_features(self):
        return {"duration": self.duration, "bitrate": self.bitrate}

    def convert(self, target_format):
        new_name = self.name.rsplit(".", 1)[0] + "." + target_format
        return AudioFile(
            file_id=self.file_id + "_new",
            name=new_name,
            path=self.path,
            size=self.size,
            owner=self.owner,
            duration=self.duration,
            bitrate=self.bitrate,
            storage=self.storage,
        )

class VideoFile(MediaFile):

    def __init__(self, file_id, name, path, size, owner,
                 width=0, height=0, fps=0.0, storage=None):
        super().__init__(file_id, name, path, size, owner, storage)
        self.media_type = "video"
        self.width = width
        self.height = height
        self.fps = fps

    def get_resolution(self):
        return f"{self.width}x{self.height}"

    def extract_features(self):
        return {"width": self.width, "height": self.height, "fps": self.fps}

    def convert(self, target_format):
        print(f"Конвертируем видео {self.name} в {target_format}")
        return None

    def extract_audio(self):
        print(f"Достаём аудио из {self.name}")
        return None

class ImageFile(MediaFile):
    
    def __init__(self, file_id, name, path, size, owner,
                 width=0, height=0, storage=None):
        super().__init__(file_id, name, path, size, owner, storage)
        self.media_type = "image"
        self.width = width
        self.height = height

    def get_resolution(self):
        return f"{self.width}x{self.height}"

    def extract_features(self):
        return {"width": self.width, "height": self.height}

    def convert(self, target_format):
        print(f"Конвертируем картинку {self.name} в {target_format}")
        return None

    def make_thumbnail(self, size):
        print(f"Делаем превью {size} для {self.name}")
        return None