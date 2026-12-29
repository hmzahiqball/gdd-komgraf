#nullable enable
using Godot;
using LorongSenja.Player;

namespace LorongSenja.Interactables;

/// <summary>
/// Skrip interaksi Loker Penyimpanan (P-05, objek [3] di Ruang Kelas R-102 s.d. R-105).
/// Memutar mesh 'DaunPintuLoker' sebesar 90 derajat pada sumbu engsel kirinya.
/// Mendukung dua mode:
/// - Loker kosong: menampilkan umpan balik "Loker kosong."
/// - Loker berisi Surat Petunjuk: membuka overlay surat (tutup E/Esc) sekaligus
///   memunculkan (spawn/reveal) Kartu Akses Ruang Staf (P-02) pada meja dosen target.
/// </summary>
public partial class LockerDoor : StaticBody3D, IInteractable
{
    [ExportGroup("Isi Loker")]
    [Export] public bool ContainsClueLetter { get; set; } = false;
    [Export] public bool RequireLevel2ForClue { get; set; } = true;
    [Export] public string EmptyFeedbackText { get; set; } = "Loker kosong.";
    [Export] public string ClueTitle { get; set; } = "SURAT PETUNJUK (LOKER)";
    [Export(PropertyHint.MultilineText)]
    public string ClueText { get; set; } =
        "Kartu Akses Ruang Staf tadi tertinggal di atas meja dosen Ruang Kelas R-104.\n\n[E / Esc] Tutup Surat";
    [Export] public NodePath? AccessCardToRevealPath { get; set; }

    [ExportGroup("Animasi Daun Pintu Loker")]
    [Export] public string DoorNodeName { get; set; } = "DaunPintuLoker";
    [Export] public float OpenAngleDegrees { get; set; } = -90.0f;
    [Export] public float OpenSpeed { get; set; } = 6.0f;

    [Signal] public delegate void LockerToggledEventHandler(bool isOpen, bool containsClue);
    [Signal] public delegate void ClueFoundEventHandler();

    public bool IsOpen { get; private set; }

    private Node3D? _doorPivot;
    private Node3D? _letterProp;
    private PickupItem? _accessCard;
    private float _closedAngleRad;
    private float _targetAngleRad;
    private bool _clueRevealed;

    public override void _Ready()
    {
        _doorPivot = FindChild(DoorNodeName, recursive: true, owned: false) as Node3D;
        _letterProp = GetNodeOrNull<Node3D>("KertasSurat");

        if (_doorPivot is not null)
        {
            _closedAngleRad = _doorPivot.Rotation.Y;
            _targetAngleRad = _closedAngleRad;
        }

        if (_letterProp is not null)
        {
            _letterProp.Visible = ContainsClueLetter;
        }

        if (AccessCardToRevealPath is not null && !AccessCardToRevealPath.IsEmpty)
        {
            _accessCard = GetNodeOrNull<PickupItem>(AccessCardToRevealPath);
        }
    }

    public override void _Process(double delta)
    {
        if (_doorPivot is null)
        {
            return;
        }

        Vector3 rot = _doorPivot.Rotation;
        if (!Mathf.IsEqualApprox(rot.Y, _targetAngleRad, 0.002f))
        {
            rot.Y = Mathf.LerpAngle(rot.Y, _targetAngleRad, Mathf.Clamp((float)delta * OpenSpeed, 0.0f, 1.0f));
            _doorPivot.Rotation = rot;
        }
    }

    public void ConfigureAsClueLocker(string title, string text, PickupItem? accessCard)
    {
        ContainsClueLetter = true;
        ClueTitle = title;
        ClueText = text;
        _accessCard = accessCard;
        _clueRevealed = false;
        if (_letterProp is not null)
        {
            _letterProp.Visible = true;
        }
    }

    public void ConfigureAsEmptyLocker(string emptyFeedback)
    {
        ContainsClueLetter = false;
        EmptyFeedbackText = string.IsNullOrWhiteSpace(emptyFeedback) ? "Loker kosong." : emptyFeedback;
        if (_letterProp is not null)
        {
            _letterProp.Visible = false;
        }
    }

    public string GetInteractionPrompt()
    {
        return IsOpen ? "[E] Tutup loker" : "[E] Periksa Loker Kelas";
    }

    public void Interact(PlayerController player)
    {
        // Gating Level 1 (Siang): mencegah pemicu teka-teki Level 2 sebelum mengerjakan tugas di Lab R-101
        if (RequireLevel2ForClue && player.CurrentStage == PlayerController.GameStage.Level1Day)
        {
            player.ShowFeedback("Belum ada alasan memeriksa loker ini. Kerjakan tugas di Lab Komputer R-101 dulu.");
            return;
        }

        IsOpen = !IsOpen;
        _targetAngleRad = IsOpen
            ? _closedAngleRad + Mathf.DegToRad(OpenAngleDegrees)
            : _closedAngleRad;

        player.RequestInteractionSfx(IsOpen ? "locker_open" : "locker_close");

        if (IsOpen)
        {
            if (ContainsClueLetter)
            {
                player.RequestInteractionSfx("paper_letter");
                player.OpenClueLetter(ClueTitle, ClueText);

                if (!_clueRevealed)
                {
                    _clueRevealed = true;
                    _accessCard ??= GetTree().CurrentScene?.FindChild("KartuAksesStaf", recursive: true, owned: false) as PickupItem;
                    _accessCard?.RevealItem();
                    EmitSignal(SignalName.ClueFound);
                }
            }
            else
            {
                player.ShowFeedback(EmptyFeedbackText);
            }
        }

        EmitSignal(SignalName.LockerToggled, IsOpen, ContainsClueLetter);
    }
}
