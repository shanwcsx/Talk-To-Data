from abc import ABC, abstractmethod
import uuid

class Cache(ABC):
    @abstractmethod
    def generate_id(self, *args, **kwargs):
        pass

    @abstractmethod
    def get(self, id, field):
        pass

    @abstractmethod
    def get_all(self, field_list) -> list:
        pass

    @abstractmethod
    def set(self, id, field, value):
        pass

    @abstractmethod
    def delete(self, id):
        pass


class MemoryCache(Cache):
    def __init__(self):
        self.cache = {}

    def generate_id(self, *args, **kwargs):
        return str(uuid.uuid4())

    def set(self, id, field, value):
        if id not in self.cache:
            self.cache[id] = {}

        self.cache[id][field] = value

    def get(self, id, field):
        if id not in self.cache:
            return None

        if field not in self.cache[id]:
            return None

        return self.cache[id][field]

    def get_all(self, field_list, data_source_id=None) -> list:
        result = []
        for id in self.cache:
            # 如果指定了数据源ID，只返回匹配的记录
            if data_source_id is not None:
                cached_data_source_id = self.get(id=id, field='data_source_id')
                if cached_data_source_id != data_source_id:
                    continue
            
            item = {
                "id": id,
                **{
                    field: self.get(id=id, field=field)
                    for field in field_list
                }
            }
            result.append(item)
        return result

    def delete(self, id):
        if id in self.cache:
            del self.cache[id]