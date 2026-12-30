#nullable enable
using Godot;

namespace LorongSenja.UI;

public partial class MainMenu : Node3D
{
    [Export] public string TargetLevelPath { get; set; } = "res://scenes/levels/level_utama.tscn";

    private Camera3D? _camera;
    private Vector3 _baseCamRotation;
    private double _time;

    public override void _Ready()
    {
        GetTree().Paused = false;
        Input.MouseMode = Input.MouseModeEnum.Visible;

        _camera = GetNodeOrNull<Camera3D>("Camera3D");
        if (_camera is not null)
        {
            _baseCamRotation = _camera.RotationDegrees;
        }

        Button tombolMulai = GetNode<Button>("UI/CenterBox/TombolMulai");
        Button tombolKeluar = GetNode<Button>("UI/CenterBox/TombolKeluar");

        tombolMulai.Pressed += OnMulaiPressed;
        tombolKeluar.Pressed += OnKeluarPressed;
    }

    public override void _Process(double delta)
    {
        // Goyangan napas kamera halus (Sin/Cos) agar panggung 3D terasa hidup
        if (_camera is null)
        {
            return;
        }

        _time += delta;
        float swayX = Mathf.Sin((float)_time * 0.9f) * 0.5f;
        float swayY = Mathf.Cos((float)_time * 0.6f) * 0.7f;
        _camera.RotationDegrees = _baseCamRotation + new Vector3(swayX, swayY, 0.0f);
    }

    private void OnMulaiPressed()
    {
        GetTree().ChangeSceneToFile(TargetLevelPath);
    }

    private void OnKeluarPressed()
    {
        GetTree().Quit();
    }
}