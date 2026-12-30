#nullable enable
using Godot;

namespace LorongSenja.Interactables;

/// <summary>
/// Pengatur pengacakan sesi teka-teki Level 2 (tanpa mengubah tata ruang gedung):
/// - Memilih 1 dari 4 loker ruang kelas (R-102 s.d. R-105) secara acak sebagai lokasi Surat Petunjuk.
/// - Memilih 1 ruang kelas lain sebagai lokasi spawn Kartu Akses (P-02) di atas Meja Dosen.
/// - Mengisi teks Surat Petunjuk serta umpan balik "jejak kecil" pada loker-loker kosong
///   secara konsisten terhadap posisi lorong cabang utara (R-102/R-103) vs selatan (R-104/R-105).
/// </summary>
public partial class PuzzleCoordinator : Node3D
{
    private readonly record struct RoomSlot(
        string RoomCode,
        string WingName,
        Vector3 CardDeskPosition,
        float CardYawDegrees);

    private static readonly RoomSlot[] ClassroomSlots =
    {
        new("R-102", "sisi utara koridor Lantai 1", new Vector3(-18.52f, 0.78f, -3.05f), -35.0f),
        new("R-103", "sisi selatan koridor Lantai 1", new Vector3(-20.28f, 0.78f, 5.25f), -35.0f),
        new("R-104", "sisi utara koridor Lantai 1", new Vector3(-33.72f, 0.78f, -3.05f), -35.0f),
        new("R-105", "sisi selatan koridor Lantai 1", new Vector3(-30.08f, 0.78f, 5.25f), -35.0f),
    };

    [Export] public bool RandomizeEachRun { get; set; } = true;
    [Export] public int DefaultClueRoomIndex { get; set; } = 0; // R-102
    [Export] public int DefaultCardRoomIndex { get; set; } = 2; // R-104

    [ExportGroup("Referensi Node")]
    [Export] public NodePath? AccessCardPath { get; set; }
    [Export] public NodePath? LockerR102Path { get; set; }
    [Export] public NodePath? LockerR103Path { get; set; }
    [Export] public NodePath? LockerR104Path { get; set; }
    [Export] public NodePath? LockerR105Path { get; set; }

    public string ActiveClueRoomCode { get; private set; } = "R-102";
    public string ActiveCardRoomCode { get; private set; } = "R-104";

    public override void _Ready()
    {
        // Defer satu frame agar _Ready() milik semua LockerDoor dan PickupItem sudah selesai
        CallDeferred(MethodName.ConfigureSessionPuzzle);
    }

    private void ConfigureSessionPuzzle()
    {
        PickupItem? accessCard = ResolveNode<PickupItem>(AccessCardPath, "KartuAksesStaf");
        LockerDoor?[] lockers =
        {
            ResolveNode<LockerDoor>(LockerR102Path, "Loker_R102"),
            ResolveNode<LockerDoor>(LockerR103Path, "Loker_R103"),
            ResolveNode<LockerDoor>(LockerR104Path, "Loker_R104"),
            ResolveNode<LockerDoor>(LockerR105Path, "Loker_R105"),
        };

        int clueIdx = Mathf.Clamp(DefaultClueRoomIndex, 0, ClassroomSlots.Length - 1);
        int cardIdx = Mathf.Clamp(DefaultCardRoomIndex, 0, ClassroomSlots.Length - 1);

        if (RandomizeEachRun)
        {
            RandomNumberGenerator rng = new();
            rng.Randomize();
            clueIdx = rng.RandiRange(0, ClassroomSlots.Length - 1);
            int offset = rng.RandiRange(1, ClassroomSlots.Length - 1);
            cardIdx = (clueIdx + offset) % ClassroomSlots.Length;
        }
        else if (cardIdx == clueIdx)
        {
            cardIdx = (clueIdx + 1) % ClassroomSlots.Length;
        }

        RoomSlot clueRoom = ClassroomSlots[clueIdx];
        RoomSlot cardRoom = ClassroomSlots[cardIdx];
        ActiveClueRoomCode = clueRoom.RoomCode;
        ActiveCardRoomCode = cardRoom.RoomCode;

        // Pindahkan Kartu Akses (tetap tersembunyi hingga Surat Petunjuk dibaca) ke Meja Dosen target
        if (accessCard is not null)
        {
            accessCard.GlobalPosition = cardRoom.CardDeskPosition;
            Vector3 rot = accessCard.Rotation;
            rot.Y = Mathf.DegToRad(cardRoom.CardYawDegrees);
            accessCard.Rotation = rot;
        }

        string clueTitle = $"SURAT PETUNJUK (LOKER {clueRoom.RoomCode})";
        string clueBody =
            $"Kartu Akses Ruang Staf tadi tertinggal di atas meja dosen Ruang Kelas {cardRoom.RoomCode} ({cardRoom.WingName}).\n\n" +
            "Tips: Nyalakan lampu meja dosen jika ruangan terasa terlalu gelap.\n\n" +
            "[E / Esc] Tutup Surat";

        for (int i = 0; i < lockers.Length; i++)
        {
            LockerDoor? locker = lockers[i];
            if (locker is null)
            {
                continue;
            }

            if (i == clueIdx)
            {
                locker.ConfigureAsClueLocker(clueTitle, clueBody, accessCard);
            }
            else
            {
                RoomSlot thisRoom = ClassroomSlots[i];
                string emptyHint = thisRoom.WingName == clueRoom.WingName
                    ? "Loker kosong — sepertinya catatan tertinggal di loker ruang kelas sebelah di lorong ini."
                    : $"Loker kosong — hanya ada memo jadwal piket kelas di {clueRoom.WingName}.";
                locker.ConfigureAsEmptyLocker(emptyHint);
            }
        }
    }

    private T? ResolveNode<T>(NodePath? path, string fallbackName) where T : Node
    {
        if (path is not null && !path.IsEmpty)
        {
            T? explicitNode = GetNodeOrNull<T>(path);
            if (explicitNode is not null)
            {
                return explicitNode;
            }
        }

        return GetParent()?.FindChild(fallbackName, recursive: true, owned: false) as T;
    }
}
