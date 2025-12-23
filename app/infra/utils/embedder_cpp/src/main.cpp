#include <torch/torch.h>
#include <torch/script.h>
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <vector>
#include <mutex>

namespace py = pybind11;

class Embedder {
public:
    // model_path — путь к TorchScript .pt
    // use_cuda — использовать CUDA, если доступна
    Embedder(
        const std::string& model_path = "infra/utils/embedder_cpp/src/all-MiniLM-L6-v2.pt", 
        bool use_cuda = false
    ): device_(
            use_cuda && torch::cuda::is_available()
            ? torch::kCUDA : torch::kCPU
        )
    {
        // Настройка числа потоков CPU (важно для inference)
        if (device_.is_cpu()) {
            int num_threads = std::thread::hardware_concurrency();
            at::set_num_threads(num_threads);
            at::set_num_interop_threads(num_threads);
        }

        // Загрузка TorchScript модели
        model_ = torch::jit::load(model_path);
        model_.eval();
        model_.to(device_);

        // Оптимизация графа под inference
        model_ = torch::jit::optimize_for_inference(model_);

        // JIT warmup — убирает первый медленный вызов
        torch::Tensor input_ids = torch::ones({48, 8}, torch::kInt64).to(device_);
        torch::Tensor attention_mask = torch::ones({48, 8}, torch::kInt64).to(device_);
        model_.forward({input_ids, attention_mask});
    }

    // Выполняет inference для батча
    // input_ids: (batch, seq_len), int64
    // attention_mask: (batch, seq_len), int64
    //
    // Возвращает:
    //   vector с одним torch::Tensor формы (batch, hidden_dim)
    std::vector<torch::Tensor> infer(
        const torch::Tensor& input_ids,
        const torch::Tensor& attention_mask
    ) {
        // Перенос входных тензоров на устройство
        torch::Tensor ids = input_ids.to(device_, /*non_blocking=*/true);
        torch::Tensor mask = attention_mask.to(device_, /*non_blocking=*/true);

        // Forward pass
        auto out = model_.forward({ids, mask});
        auto dict = out.toGenericDict();

        // last_hidden_state: (batch, seq_len, hidden_dim)
        torch::Tensor hidden = dict.at("last_hidden_state").toTensor();

        return mean_pooling(hidden, mask);
    }

private:
    torch::Device device_;
    torch::jit::Module model_;

    // Mean pooling с учётом attention_mask
    // hidden: (batch, seq_len, hidden_dim)
    // attention_mask: (batch, seq_len)
    std::vector<torch::Tensor> mean_pooling(
        const torch::Tensor& hidden,
        const torch::Tensor& attention_mask
    ) {
        // mask -> float32 для умножения
        auto mask = attention_mask.to(torch::kFloat32);

        // Обнуляем паддинги
        auto masked_hidden = hidden * mask.unsqueeze(-1);

        // Суммируем по seq_len
        auto sum_hidden = masked_hidden.sum(1);

        // Количество валидных токенов
        auto lengths = mask.sum(1).clamp_min(1).unsqueeze(-1);

        // Среднее
        auto mean_pooled = sum_hidden.div(lengths);

        // Возвращаем батч целиком
        auto norm = mean_pooled.norm(2, /*dim=*/1, /*keepdim=*/true).clamp_min(1e-12);
        auto normalized = mean_pooled / norm;

        return {normalized};
    }
};

// Pybind11 интерфейс
PYBIND11_MODULE(embedder_cpp, m) {
    m.doc() = R"doc(
Высокопроизводительный эмбеддер на LibTorch.

Модуль предоставляет C++-реализацию инференса
sentence-transformers (all-MiniLM-L6-v2),
оптимизированную для батчевого CPU/GPU-инференса.

Назначение:
- Быстрое получение эмбеддингов предложений
- Минимальные накладные расходы Python
- Контроль над потоками и памятью
)doc";

    py::class_<Embedder>(m, "Embedder", R"doc(
Embedder — обёртка над TorchScript-моделью.

Модель загружается ОДИН раз при создании объекта.
Экземпляр предназначен для многократного вызова infer().

Рекомендуется:
- создать один экземпляр
- использовать его для всех батчей

Параметры
----------
model_path : str
    Путь к TorchScript-модели (.pt).
use_cuda : bool
    Использовать CUDA, если доступна (по умолчанию False).
)doc")
        .def(
            py::init<const std::string&, bool>(),
            py::arg("model_path") = "infra/utils/embedder_cpp/src/all-MiniLM-L6-v2.pt",
            py::arg("use_cuda") = false
        )
        .def(
            "infer",
            &Embedder::infer,
            py::arg("input_ids"),
            py::arg("attention_mask"),
            R"doc(
Выполняет инференс для батча токенизированных предложений.

Параметры
---------
input_ids : torch.Tensor
    Tensor int64 формы (batch_size, seq_len),
    полученный из HF tokenizer.
attention_mask : torch.Tensor
    Tensor int64 формы (batch_size, seq_len),
    маска внимания.

Возвращает
----------
List[torch.Tensor]
    Список из одного torch.Tensor формы (batch_size, hidden_dim),
    содержащего mean-pooled sentence embeddings.

)doc"
        );
}
