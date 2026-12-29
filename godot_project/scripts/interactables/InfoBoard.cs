#nullable enable
using Godot;
using LorongSenja.Player;

namespace LorongSenja.Interactables;

/// <summary>
/// Skrip interaksi untuk Papan Pengumuman / Informasi Gedung (memanfaatkan aset R-01 milik Rafi).
/// Membantu pemain mengenali tata letak ruangan saat Level 1 (Siang) tanpa tekanan waktu
/// maupun memeriksa kembali arah lorong saat Level 2-3.
/// </summary>
public partial class InfoBoard : StaticBody3D, IInteractable
{
    [Export] public string PromptText { get; set; } = "[E] Baca Papan Informasi Gedung";
    [Export] public string BoardTitle { get; set; } = "PAPAN INFORMASI & DENAH GEDUNG JURUSAN";

    [Export(PropertyHint.MultilineText)]
    public string BoardContent { get; set; } =
        "PETUNJUK RUANGAN LANTAI 1:\n" +
        "• Lab Komputer (R-101)     : Sisi barat lorong utama\n" +
        "• Kelas R-102 & R-103      : Lorong cabang timur (Utara)\n" +
        "• Kelas R-104 & R-105      : Lorong cabang timur (Selatan)\n" +
        "• Ruang Staf Jurusan       : Ujung utara lorong utama (perlu Kartu Akses)\n\n" +
        "Perhatian: Gedung dikunci otomatis menjelang malam. Selesaikan tugas di Lab R-101 sebelum senja.\n\n" +
        "[E / Esc] Tutup Papan";

    public string GetInteractionPrompt()
    {
        return PromptText;
    }

    public void Interact(PlayerController player)
    {
        player.RequestInteractionSfx("paper_letter");
        player.OpenReadingOverlay(BoardTitle, BoardContent, isClueLetter: false);
    }
}
