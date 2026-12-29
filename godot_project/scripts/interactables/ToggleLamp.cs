#nullable enable
using Godot;
using LorongSenja.Player;

namespace LorongSenja.Interactables;

/// <summary>
/// Skrip interaksi nyala/padam untuk aset P-04 Lampu Meja Interaktif (Uji Lentera Modul 3).
/// Mengubah visibilitas Light3D serta emisi material pada mesh 'Bohlam' secara dinamis.
/// </summary>
public partial class ToggleLamp : StaticBody3D, IInteractable
{
    [Export] public bool IsLit { get; set; } = false;
    [Export] public NodePath? LightNodePath { get; set; }
    [Export] public NodePath? BulbMeshPath { get; set; }
    [Export] public float LitEmissionEnergy { get; set; } = 5.0f;

    [Signal] public delegate void LampToggledEventHandler(bool isLit);

    private Light3D? _light;
    private MeshInstance3D? _bulbMesh;
    private StandardMaterial3D? _bulbMaterial;

    public override void _Ready()
    {
        if (LightNodePath is not null && !LightNodePath.IsEmpty)
        {
            _light = GetNodeOrNull<Light3D>(LightNodePath);
        }

        if (BulbMeshPath is not null && !BulbMeshPath.IsEmpty)
        {
            _bulbMesh = GetNodeOrNull<MeshInstance3D>(BulbMeshPath);
        }
        else
        {
            _bulbMesh = FindChild("Bohlam", recursive: true, owned: false) as MeshInstance3D;
        }

        if (_bulbMesh is not null)
        {
            Material? activeMat = _bulbMesh.GetActiveMaterial(0);
            if (activeMat is StandardMaterial3D stdMat)
            {
                _bulbMaterial = (StandardMaterial3D)stdMat.Duplicate();
                _bulbMesh.SetSurfaceOverrideMaterial(0, _bulbMaterial);
            }
        }

        ApplyLampState();
    }

    public string GetInteractionPrompt()
    {
        return IsLit ? "[E] Padamkan lampu" : "[E] Nyalakan lampu";
    }

    public void Interact(PlayerController player)
    {
        IsLit = !IsLit;
        ApplyLampState();
        player.RequestInteractionSfx("lamp_toggle");
        EmitSignal(SignalName.LampToggled, IsLit);
    }

    private void ApplyLampState()
    {
        if (_light is not null)
        {
            _light.Visible = IsLit;
        }

        if (_bulbMaterial is not null)
        {
            _bulbMaterial.EmissionEnabled = IsLit;
            _bulbMaterial.EmissionEnergyMultiplier = IsLit ? LitEmissionEnergy : 0.0f;
        }
    }
}
