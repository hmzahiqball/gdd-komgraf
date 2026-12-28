#nullable enable
using Godot;
using LorongSenja.Environment;
using LorongSenja.Player;

namespace LorongSenja.Interactables;

/// <summary>
/// Skrip interaksi Komputer Tugas Lab (H-03, objek [2] di Lab Komputer R-101).
/// Mengubah permainan dari Level 1 (Siang) ke Level 2 (Senja):
/// memicu LightingManager.ApplySunsetMode(), mengunci Pintu Lobi Utama,
/// dan mengirim signal LabTaskCompleted untuk transisi Layar Hitam (Skip Scene).
/// </summary>
public partial class LabComputer : StaticBody3D, IInteractable
{
    [Export] public string PromptText { get; set; } = "[E] Kerjakan Tugas";
    [Export] public NodePath? LightingManagerPath { get; set; }
    [Export] public NodePath? LobbyDoorPath { get; set; }

    [Signal] public delegate void TaskCompletedEventHandler();

    public bool IsCompleted { get; private set; }

    private LightingManager? _lightingManager;
    private InteractableDoor? _lobbyDoor;

    public override void _Ready()
    {
        if (LightingManagerPath is not null && !LightingManagerPath.IsEmpty)
        {
            _lightingManager = GetNodeOrNull<LightingManager>(LightingManagerPath);
        }

        if (LobbyDoorPath is not null && !LobbyDoorPath.IsEmpty)
        {
            _lobbyDoor = GetNodeOrNull<InteractableDoor>(LobbyDoorPath);
        }
    }

    public string GetInteractionPrompt()
    {
        return IsCompleted ? string.Empty : PromptText;
    }

    public void Interact(PlayerController player)
    {
        if (IsCompleted)
        {
            return;
        }

        IsCompleted = true;
        player.RequestInteractionSfx("computer_use");

        // Pastikan referensi ditemukan walau tidak diisi manual di Inspector
        _lightingManager ??= GetTree().CurrentScene?.FindChild("LightingManager", recursive: true, owned: false) as LightingManager;
        _lobbyDoor ??= GetTree().CurrentScene?.FindChild("Pintu_LobiUtama", recursive: true, owned: false) as InteractableDoor;

        _lightingManager?.ApplySunsetMode();
        _lobbyDoor?.LockForSunset();

        player.CompleteLabTask();
        player.ShowFeedback("Kamu mengerjakan tugas hingga tertidur... Kini sudah senja. Keluar melalui pintu lobi.");

        EmitSignal(SignalName.TaskCompleted);
    }
}
