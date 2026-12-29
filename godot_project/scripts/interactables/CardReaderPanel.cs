#nullable enable
using Godot;
using LorongSenja.Player;

namespace LorongSenja.Interactables;

/// <summary>
/// Skrip interaksi Panel Pembaca Kartu (P-03) di samping Pintu Ruang Staf [5].
/// - Tanpa Kartu Akses: LED 'IndikatorMerah' berkedip, memicu Timer Senja 7 menit.
/// - Dengan Kartu Akses: LED beralih ke 'IndikatorHijau' dan membuka Pintu Ruang Staf.
/// </summary>
public partial class CardReaderPanel : StaticBody3D, IInteractable
{
    [Export] public NodePath? TargetDoorPath { get; set; }
    [Export] public bool RequireLevel2ForAccess { get; set; } = true;
    [Export] public string PromptText { get; set; } = "[E] Tempelkan Kartu Akses";
    [Export] public float BlinkDurationSeconds { get; set; } = 1.5f;
    [Export] public float BlinkFrequencyHz { get; set; } = 6.0f;
    [Export] public float IdleRedEnergy { get; set; } = 1.4f;
    [Export] public float ActiveLedEnergy { get; set; } = 5.0f;

    [Signal] public delegate void AccessDeniedEventHandler();
    [Signal] public delegate void AccessGrantedEventHandler();

    public bool IsUnlocked { get; private set; }

    private InteractableDoor? _targetDoor;
    private StandardMaterial3D? _redMat;
    private StandardMaterial3D? _greenMat;
    private float _blinkRemaining;
    private float _blinkElapsed;

    public override void _Ready()
    {
        if (TargetDoorPath is not null && !TargetDoorPath.IsEmpty)
        {
            _targetDoor = GetNodeOrNull<InteractableDoor>(TargetDoorPath);
        }

        _redMat = DuplicateChildMeshMaterial("IndikatorMerah");
        _greenMat = DuplicateChildMeshMaterial("IndikatorHijau");

        ApplyLockedVisual();
    }

    public override void _Process(double delta)
    {
        if (IsUnlocked || _blinkRemaining <= 0.0f)
        {
            return;
        }

        float dt = (float)delta;
        _blinkRemaining -= dt;
        _blinkElapsed += dt;

        if (_blinkRemaining <= 0.0f)
        {
            ApplyLockedVisual();
            return;
        }

        bool flashOn = Mathf.Sin(_blinkElapsed * Mathf.Tau * BlinkFrequencyHz) >= 0.0f;
        SetEmission(_redMat, flashOn, flashOn ? ActiveLedEnergy : 0.0f);
        SetEmission(_greenMat, false, 0.0f);
    }

    public string GetInteractionPrompt()
    {
        return IsUnlocked ? string.Empty : PromptText;
    }

    public void Interact(PlayerController player)
    {
        if (IsUnlocked)
        {
            return;
        }

        if (RequireLevel2ForAccess && player.CurrentStage == PlayerController.GameStage.Level1Day)
        {
            TriggerDeniedBlink();
            player.RequestInteractionSfx("card_denied");
            player.ShowFeedback("Akses Ruang Staf terkunci. Kerjakan tugas di Lab Komputer R-101 dulu.");
            return;
        }

        if (!player.HasAccessCard)
        {
            TriggerDeniedBlink();
            player.RequestInteractionSfx("card_denied");
            player.TriggerStaffTimer();
            player.ShowFeedback("Pintu Ruang Staf terkunci — cari Kartu Akses dulu.");
            EmitSignal(SignalName.AccessDenied);
            return;
        }

        SetGrantedVisual();
        player.RequestInteractionSfx("card_granted");

        _targetDoor ??= GetTree().CurrentScene?.FindChild("Pintu_RuangStaf", recursive: true, owned: false) as InteractableDoor;
        if (_targetDoor is not null)
        {
            _targetDoor.UnlockAndOpen(player);
        }
        else
        {
            player.AdvanceToLevel3();
            player.ShowFeedback("Pintu Ruang Staf terbuka.");
        }

        EmitSignal(SignalName.AccessGranted);
    }

    public void TriggerDeniedBlink()
    {
        if (IsUnlocked)
        {
            return;
        }

        _blinkRemaining = BlinkDurationSeconds;
        _blinkElapsed = 0.0f;
    }

    public void SetGrantedVisual()
    {
        IsUnlocked = true;
        _blinkRemaining = 0.0f;
        SetEmission(_redMat, false, 0.0f);
        SetEmission(_greenMat, true, ActiveLedEnergy);
    }

    private void ApplyLockedVisual()
    {
        SetEmission(_redMat, true, IdleRedEnergy);
        SetEmission(_greenMat, false, 0.0f);
    }

    private StandardMaterial3D? DuplicateChildMeshMaterial(string meshName)
    {
        if (FindChild(meshName, recursive: true, owned: false) is not MeshInstance3D mesh)
        {
            return null;
        }

        if (mesh.GetActiveMaterial(0) is not StandardMaterial3D stdMat)
        {
            return null;
        }

        StandardMaterial3D duplicate = (StandardMaterial3D)stdMat.Duplicate();
        mesh.SetSurfaceOverrideMaterial(0, duplicate);
        return duplicate;
    }

    private static void SetEmission(StandardMaterial3D? material, bool enabled, float energy)
    {
        if (material is null)
        {
            return;
        }

        material.EmissionEnabled = enabled;
        material.EmissionEnergyMultiplier = enabled ? energy : 0.0f;
    }
}
