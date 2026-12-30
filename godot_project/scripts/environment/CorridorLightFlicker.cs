#nullable enable
using System.Collections.Generic;
using Godot;

namespace LorongSenja.Environment;

/// Pengendali lampu dinding lorong utama dan efek kedip saat klimaks (Modul 1B)
/// — Bagian Hilmi Kautsar (251511041).

public partial class CorridorLightFlicker : Node3D
{
    private sealed class LampUnit
    {
        public Light3D? Light { get; init; }
        public StandardMaterial3D? BulbMaterial { get; init; }
        public float NextTickSeconds { get; set; }
    }

    [ExportGroup("Cahaya Siang (Putih Lembut)")]
    [Export] public Color DayLightColor { get; set; } = new(0.96f, 0.97f, 1.0f);
    [Export] public Color DayBulbAlbedoColor { get; set; } = new(0.96f, 0.97f, 0.99f);
    [Export] public float DayLightEnergy { get; set; } = 0.38f;
    [Export] public float DayEmissionEnergy { get; set; } = 1.10f;

    [ExportGroup("Cahaya Senja & Klimaks")]
    [Export] public Color SunsetLightColor { get; set; } = new(1.0f, 0.80f, 0.45f);
    [Export] public Color SunsetBulbAlbedoColor { get; set; } = new(1.0f, 0.93f, 0.78f);
    [Export] public Color SunsetEmissionColor { get; set; } = new(1.0f, 0.80f, 0.40f);
    [Export] public float BaseLightEnergy { get; set; } = 1.15f;
    [Export] public float BaseEmissionEnergy { get; set; } = 4.0f;
    [Export] public float MinFlickerInterval { get; set; } = 0.05f;
    [Export] public float MaxFlickerInterval { get; set; } = 0.22f;

    public bool IsFlickering { get; private set; }

    private readonly List<LampUnit> _lamps = new();
    private readonly RandomNumberGenerator _rng = new();

    public override void _Ready()
    {
        _rng.Randomize();
        CollectCorridorLamps();
    }

    public override void _Process(double delta)
    {
        if (!IsFlickering || _lamps.Count == 0)
        {
            return;
        }

        float dt = (float)delta;
        foreach (LampUnit lamp in _lamps)
        {
            lamp.NextTickSeconds -= dt;
            if (lamp.NextTickSeconds > 0.0f)
            {
                continue;
            }

            lamp.NextTickSeconds = _rng.RandfRange(MinFlickerInterval, MaxFlickerInterval);
            float roll = _rng.Randf();

            // Variasi kedip tegangan listrik: mati sesaat, redup, normal, atau lonjakan terang
            float factor = roll switch
            {
                < 0.22f => 0.0f,
                < 0.50f => 0.25f,
                < 0.88f => 1.0f,
                _ => 1.35f,
            };

            ApplyLampFactor(lamp, factor);
        }
    }

    public void SetDayWhiteLights()
    {
        if (_lamps.Count == 0)
        {
            CollectCorridorLamps();
        }

        IsFlickering = false;
        foreach (LampUnit lamp in _lamps)
        {
            if (lamp.Light is not null)
            {
                lamp.Light.Visible = true;
                lamp.Light.LightColor = DayLightColor;
                lamp.Light.LightEnergy = DayLightEnergy;
            }

            if (lamp.BulbMaterial is not null)
            {
                lamp.BulbMaterial.AlbedoColor = DayBulbAlbedoColor;
                lamp.BulbMaterial.EmissionEnabled = true;
                lamp.BulbMaterial.Emission = DayLightColor;
                lamp.BulbMaterial.EmissionEnergyMultiplier = DayEmissionEnergy;
            }
        }
    }

    public void SetLightsSteady(bool enabled)
    {
        if (_lamps.Count == 0)
        {
            CollectCorridorLamps();
        }

        IsFlickering = false;
        ApplySunsetPalette();
        float factor = enabled ? 1.0f : 0.0f;
        foreach (LampUnit lamp in _lamps)
        {
            ApplyLampFactor(lamp, factor);
        }
    }

    public void StartClimaxFlicker()
    {
        if (_lamps.Count == 0)
        {
            CollectCorridorLamps();
        }

        ApplySunsetPalette();
        IsFlickering = true;
        foreach (LampUnit lamp in _lamps)
        {
            lamp.NextTickSeconds = _rng.RandfRange(0.0f, MaxFlickerInterval);
        }
    }

    private void ApplySunsetPalette()
    {
        foreach (LampUnit lamp in _lamps)
        {
            if (lamp.Light is not null)
            {
                lamp.Light.LightColor = SunsetLightColor;
            }

            if (lamp.BulbMaterial is not null)
            {
                lamp.BulbMaterial.AlbedoColor = SunsetBulbAlbedoColor;
                lamp.BulbMaterial.Emission = SunsetEmissionColor;
            }
        }
    }

    private void CollectCorridorLamps()
    {
        _lamps.Clear();
        foreach (Node child in GetChildren())
        {
            Light3D? light = child.FindChild("OmniLight3D", recursive: true, owned: false) as Light3D;
            MeshInstance3D? bulbMesh = child.FindChild("BohlamLampu", recursive: true, owned: false) as MeshInstance3D;
            StandardMaterial3D? bulbMat = null;

            if (bulbMesh?.GetActiveMaterial(0) is StandardMaterial3D stdMat)
            {
                bulbMat = (StandardMaterial3D)stdMat.Duplicate();
                bulbMesh.SetSurfaceOverrideMaterial(0, bulbMat);
            }

            _lamps.Add(new LampUnit
            {
                Light = light,
                BulbMaterial = bulbMat,
                NextTickSeconds = 0.0f,
            });
        }
    }

    private void ApplyLampFactor(LampUnit lamp, float factor)
    {
        bool visible = factor > 0.001f;
        if (lamp.Light is not null)
        {
            lamp.Light.Visible = visible;
            lamp.Light.LightEnergy = BaseLightEnergy * factor;
        }

        if (lamp.BulbMaterial is not null)
        {
            lamp.BulbMaterial.EmissionEnabled = visible;
            lamp.BulbMaterial.EmissionEnergyMultiplier = BaseEmissionEnergy * factor;
        }
    }
}