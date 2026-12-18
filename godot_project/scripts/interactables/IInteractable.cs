using LorongSenja.Player;

namespace LorongSenja.Interactables;

/// <summary>
/// Kontrak standar untuk seluruh objek interaktif Modul 3 yang dideteksi RayCast3D pemain.
/// </summary>
public interface IInteractable
{
    /// <summary>
    /// Teks petunjuk interaksi yang ditampilkan di HUD saat bidikan mengarah ke objek.
    /// Kembalikan string kosong jika objek sedang tidak dapat diinteraksi.
    /// </summary>
    string GetInteractionPrompt();

    /// <summary>
    /// Aksi yang dijalankan saat pemain menekan tombol interaksi (E).
    /// </summary>
    void Interact(PlayerController player);
}
