#nullable enable
using Godot;
using LorongSenja.Player;

namespace LorongSenja.Interactables;

/// <summary>
/// Skrip interaksi untuk aset H-01 Pintu Gedung (Pintu Lobi Utama [1] & Pintu Ruang Staf [5]).
/// Dipasang pada root instance PropPintuGedung; RayCast3D yang mengenai DoorBody
/// otomatis diteruskan ke skrip ini oleh PlayerController.ResolveInteractable().
/// </summary>
public partial class InteractableDoor : Node3D, IInteractable
{
    public enum DoorRole
    {
        Generic = 0,
        LobbyMainDoor = 1,
        StaffRoomDoor = 2,
    }

    [ExportGroup("Peran Pintu")]
    [Export] public DoorRole Role { get; set; } = DoorRole.Generic;
    [Export] public bool StartsOpen { get; set; } = false;
    [Export] public bool StartsLocked { get; set; } = false;

    [ExportGroup("Animasi Daun Pintu")]
    [Export] public NodePath DoorLeafPath { get; set; } = new("DaunPintu");
    [Export] public NodePath? SecondDoorLeafPath { get; set; }
    [Export] public float ClosedAngleDegrees { get; set; } = 0.0f;
    [Export] public float OpenAngleDegrees { get; set; } = 90.0f;
    [Export] public float OpenSpeed { get; set; } = 5.5f;

    [ExportGroup("Tautan Opsional (Ruang Staf)")]
    [Export] public NodePath? LinkedPanelPath { get; set; }

    [Signal] public delegate void DoorStateChangedEventHandler(bool isOpen, bool isLocked);

    public bool IsOpen { get; private set; }
    public bool IsLocked { get; private set; }

    private Node3D? _doorLeaf;
    private Node3D? _secondDoorLeaf;
    private CardReaderPanel? _linkedPanel;
    private float _targetAngleRad;

    public override void _Ready()
    {
        _doorLeaf = GetNodeOrNull<Node3D>(DoorLeafPath)
            ?? FindChild("DaunPintu", recursive: true, owned: false) as Node3D;

        if (SecondDoorLeafPath is not null && !SecondDoorLeafPath.IsEmpty)
        {
            _secondDoorLeaf = GetNodeOrNull<Node3D>(SecondDoorLeafPath);
        }
        else
        {
            _secondDoorLeaf = FindChild("DaunPintuKanan", recursive: true, owned: false) as Node3D;
        }

        if (LinkedPanelPath is not null && !LinkedPanelPath.IsEmpty)
        {
            _linkedPanel = GetNodeOrNull<CardReaderPanel>(LinkedPanelPath);
        }

        IsOpen = StartsOpen;
        IsLocked = StartsLocked;
        _targetAngleRad = Mathf.DegToRad(IsOpen ? OpenAngleDegrees : ClosedAngleDegrees);

        if (_doorLeaf is not null)
        {
            Vector3 rot = _doorLeaf.Rotation;
            rot.Y = _targetAngleRad;
            _doorLeaf.Rotation = rot;
        }

        if (_secondDoorLeaf is not null)
        {
            Vector3 rot = _secondDoorLeaf.Rotation;
            rot.Y = -_targetAngleRad;
            _secondDoorLeaf.Rotation = rot;
        }
    }

    public override void _Process(double delta)
    {
        if (_doorLeaf is not null)
        {
            Vector3 rot = _doorLeaf.Rotation;
            if (!Mathf.IsEqualApprox(rot.Y, _targetAngleRad, 0.002f))
            {
                rot.Y = Mathf.LerpAngle(rot.Y, _targetAngleRad, Mathf.Clamp((float)delta * OpenSpeed, 0.0f, 1.0f));
                _doorLeaf.Rotation = rot;
            }
        }

        if (_secondDoorLeaf is not null)
        {
            float mirrorTarget = -_targetAngleRad;
            Vector3 rot = _secondDoorLeaf.Rotation;
            if (!Mathf.IsEqualApprox(rot.Y, mirrorTarget, 0.002f))
            {
                rot.Y = Mathf.LerpAngle(rot.Y, mirrorTarget, Mathf.Clamp((float)delta * OpenSpeed, 0.0f, 1.0f));
                _secondDoorLeaf.Rotation = rot;
            }
        }
    }

    public string GetInteractionPrompt()
    {
        return Role switch
        {
            DoorRole.LobbyMainDoor => IsLocked
                ? "[E] Buka Pintu Lobi Utama"
                : (IsOpen ? "[E] Tutup Pintu Lobi" : "[E] Masuk Gedung"),

            DoorRole.StaffRoomDoor => IsLocked
                ? "[E] Buka Pintu Ruang Staf"
                : (IsOpen ? "[E] Tutup Pintu Ruang Staf" : "[E] Buka Pintu Ruang Staf"),

            _ => IsOpen ? "[E] Tutup pintu" : "[E] Buka pintu",
        };
    }

    public void Interact(PlayerController player)
    {
        switch (Role)
        {
            case DoorRole.LobbyMainDoor:
                HandleLobbyDoor(player);
                break;

            case DoorRole.StaffRoomDoor:
                HandleStaffDoor(player);
                break;

            default:
                ToggleGenericDoor(player);
                break;
        }
    }

    /// <summary>
    /// Dipanggil oleh LabComputer saat transisi ke Level 2 (Senja):
    /// menutup dan mengunci Pintu Lobi Utama hingga Kunci Lobi Utama ditemukan.
    /// </summary>
    public void LockForSunset()
    {
        IsLocked = true;
        SetDoorOpen(false, instant: true);
        EmitSignal(SignalName.DoorStateChanged, IsOpen, IsLocked);
    }

    /// <summary>
    /// Dipanggil oleh CardReaderPanel (P-03) ketika Kartu Akses valid ditempelkan.
    /// </summary>
    public void UnlockAndOpen(PlayerController player)
    {
        IsLocked = false;
        SetDoorOpen(true);
        player.RequestInteractionSfx("door_open");

        if (Role == DoorRole.StaffRoomDoor)
        {
            player.AdvanceToLevel3();
            player.ShowFeedback("Pintu Ruang Staf terbuka.");
        }

        EmitSignal(SignalName.DoorStateChanged, IsOpen, IsLocked);
    }

    private void HandleLobbyDoor(PlayerController player)
    {
        // Level 1 (Siang): pintu terbuka/bisa dibuka bebas untuk masuk menuju Lab R-101
        if (player.CurrentStage == PlayerController.GameStage.Level1Day && !IsLocked)
        {
            SetDoorOpen(!IsOpen);
            player.RequestInteractionSfx("door_open");
            EmitSignal(SignalName.DoorStateChanged, IsOpen, IsLocked);
            return;
        }

        // Level 2-3 tanpa Kunci Lobi Utama
        if (!player.HasLobbyKey)
        {
            player.RequestInteractionSfx("door_locked");
            player.NotifyLobbyDoorCheckedLocked();
            player.ShowFeedback("Pintu Lobi terkunci. Periksa Ruang Staf atau cari kunci keluar.");
            return;
        }

        // Level 3 dengan Kunci Lobi Utama -> Menang!
        IsLocked = false;
        SetDoorOpen(true);
        player.RequestInteractionSfx("door_open");
        player.ShowFeedback("Pintu Lobi Utama terbuka! Kamu berhasil keluar sebelum malam tiba.");
        EmitSignal(SignalName.DoorStateChanged, IsOpen, IsLocked);
        player.TriggerWin();
    }

    private void HandleStaffDoor(PlayerController player)
    {
        if (!IsLocked)
        {
            SetDoorOpen(!IsOpen);
            player.RequestInteractionSfx("door_open");
            EmitSignal(SignalName.DoorStateChanged, IsOpen, IsLocked);
            return;
        }

        if (player.CurrentStage == PlayerController.GameStage.Level1Day)
        {
            player.RequestInteractionSfx("door_locked");
            player.ShowFeedback("Ruang Staf terkunci. Kerjakan tugas di Lab Komputer R-101 terlebih dahulu.");
            return;
        }

        if (!player.HasAccessCard)
        {
            player.RequestInteractionSfx("door_locked");
            _linkedPanel?.TriggerDeniedBlink();
            player.TriggerStaffTimer();
            player.ShowFeedback("Pintu Ruang Staf terkunci — cari Kartu Akses dulu.");
            return;
        }

        _linkedPanel?.SetGrantedVisual();
        UnlockAndOpen(player);
    }

    private void ToggleGenericDoor(PlayerController player)
    {
        if (IsLocked)
        {
            player.RequestInteractionSfx("door_locked");
            player.ShowFeedback("Pintu terkunci.");
            return;
        }

        SetDoorOpen(!IsOpen);
        player.RequestInteractionSfx("door_open");
        EmitSignal(SignalName.DoorStateChanged, IsOpen, IsLocked);
    }

    private void SetDoorOpen(bool open, bool instant = false)
    {
        IsOpen = open;
        _targetAngleRad = Mathf.DegToRad(IsOpen ? OpenAngleDegrees : ClosedAngleDegrees);

        if (instant && _doorLeaf is not null)
        {
            Vector3 rot = _doorLeaf.Rotation;
            rot.Y = _targetAngleRad;
            _doorLeaf.Rotation = rot;
        }

        if (instant && _secondDoorLeaf is not null)
        {
            Vector3 rot = _secondDoorLeaf.Rotation;
            rot.Y = -_targetAngleRad;
            _secondDoorLeaf.Rotation = rot;
        }
    }
}
