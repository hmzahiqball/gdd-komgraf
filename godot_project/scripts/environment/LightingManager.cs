#nullable enable
using Godot;
using LorongSenja.Player;

namespace LorongSenja.Environment;


/// Pengatur transisi pencahayaan Siang -> Senja -> Klimaks -> Malam/Blackout (Modul 1B)
/// — Bagian Hilmi Kautsar (251511041).

public partial class LightingManager : Node3D
{
    public enum LightingPhase
    {
        Day = 0,
        Sunset = 1,
        Climax = 2,
        Blackout = 3,
    }

    [ExportGroup("Referensi Node Level")]
    [Export] public WorldEnvironment? WorldEnv { get; set; }
    [Export] public DirectionalLight3D? SunLight { get; set; }
    [Export] public Node3D? DayCeilingLights { get; set; }
    [Export] public CorridorLightFlicker? CorridorFlicker { get; set; }
    [Export] public PlayerController? Player { get; set; }

    [ExportGroup("Pengaturan Awal & Uji Coba")]
    [Export] public LightingPhase InitialPhase { get; set; } = LightingPhase.Day;
    [Export] public bool EnableDebugHotkeys { get; set; } = true;

    [Signal] public delegate void PhaseChangedEventHandler(LightingPhase newPhase);

    public LightingPhase CurrentPhase { get; private set; }

    private Godot.Environment? _runtimeEnv;
    private ProceduralSkyMaterial? _runtimeSkyMat;

    public override void _Ready()
    {
        WorldEnv ??= GetNodeOrNull<WorldEnvironment>("../WorldEnvironment");
        SunLight ??= GetNodeOrNull<DirectionalLight3D>("../DirectionalLight3D");
        DayCeilingLights ??= GetNodeOrNull<Node3D>("../DayCeilingLights");
        CorridorFlicker ??= GetNodeOrNull<CorridorLightFlicker>("../CorridorLights");
        Player ??= GetNodeOrNull<PlayerController>("../Player");

        PrepareRuntimeEnvironment();

        if (Player is not null)
        {
            Player.InventoryUpdated += OnPlayerInventoryUpdated;
        }

        SetPhase(InitialPhase);
    }

    public override void _ExitTree()
    {
        if (Player is not null)
        {
            Player.InventoryUpdated -= OnPlayerInventoryUpdated;
        }
    }

    public override void _UnhandledInput(InputEvent inputEvent)
    {
        if (!EnableDebugHotkeys || inputEvent is not InputEventKey { Pressed: true, Echo: false } keyEvent)
        {
            return;
        }

        // Tombol uji cepat di F6: [1] Siang, [2] Senja, [3] Klimaks Kedip, [4] Mati Lampu
        switch (keyEvent.Keycode)
        {
            case Key.Key1:
                SetPhase(LightingPhase.Day);
                break;
            case Key.Key2:
                SetPhase(LightingPhase.Sunset);
                break;
            case Key.Key3:
                SetPhase(LightingPhase.Climax);
                break;
            case Key.Key4:
                SetPhase(LightingPhase.Blackout);
                break;
        }
    }

    public void ApplyDayMode() => SetPhase(LightingPhase.Day);
    public void ApplySunsetMode() => SetPhase(LightingPhase.Sunset);
    public void ApplyClimaxMode() => SetPhase(LightingPhase.Climax);
    public void ApplyBlackoutMode() => SetPhase(LightingPhase.Blackout);

    public void SetPhase(LightingPhase phase)
    {
        CurrentPhase = phase;

        switch (phase)
        {
            case LightingPhase.Day:
                ConfigureSkyAndAmbient(
                    skyTop: new Color(0.24f, 0.48f, 0.82f),
                    skyHorizon: new Color(0.72f, 0.82f, 0.94f),
                    groundHorizon: new Color(0.52f, 0.56f, 0.60f),
                    ambientColor: new Color(0.76f, 0.80f, 0.88f),
                    ambientEnergy: 0.68f
                );
                ConfigureSun(
                    visible: true,
                    rotationDeg: new Vector3(-55.0f, -45.0f, 0.0f),
                    color: new Color(1.0f, 0.97f, 0.90f),
                    energy: 1.25f
                );
                SetCeilingLightsVisible(true);
                CorridorFlicker?.SetLightsSteady(false);
                break;

            case LightingPhase.Sunset:
                ConfigureSkyAndAmbient(
                    skyTop: new Color(0.11f, 0.14f, 0.24f),
                    skyHorizon: new Color(0.76f, 0.36f, 0.20f),
                    groundHorizon: new Color(0.28f, 0.18f, 0.14f),
                    ambientColor: new Color(0.28f, 0.20f, 0.22f),
                    ambientEnergy: 0.32f
                );
                ConfigureSun(
                    visible: true,
                    rotationDeg: new Vector3(-18.0f, -105.0f, 0.0f),
                    color: new Color(1.0f, 0.62f, 0.34f),
                    energy: 0.85f
                );
                SetCeilingLightsVisible(false);
                CorridorFlicker?.SetLightsSteady(true);
                break;

            case LightingPhase.Climax:
                ConfigureSkyAndAmbient(
                    skyTop: new Color(0.06f, 0.07f, 0.14f),
                    skyHorizon: new Color(0.42f, 0.16f, 0.12f),
                    groundHorizon: new Color(0.14f, 0.09f, 0.09f),
                    ambientColor: new Color(0.18f, 0.13f, 0.16f),
                    ambientEnergy: 0.20f
                );
                ConfigureSun(
                    visible: true,
                    rotationDeg: new Vector3(-10.0f, -105.0f, 0.0f),
                    color: new Color(0.88f, 0.40f, 0.22f),
                    energy: 0.35f
                );
                SetCeilingLightsVisible(false);
                CorridorFlicker?.StartClimaxFlicker();
                break;

            case LightingPhase.Blackout:
                ConfigureSkyAndAmbient(
                    skyTop: new Color(0.02f, 0.02f, 0.05f),
                    skyHorizon: new Color(0.05f, 0.04f, 0.08f),
                    groundHorizon: new Color(0.03f, 0.03f, 0.05f),
                    ambientColor: new Color(0.08f, 0.08f, 0.12f),
                    ambientEnergy: 0.08f
                );
                ConfigureSun(
                    visible: false,
                    rotationDeg: new Vector3(-10.0f, -105.0f, 0.0f),
                    color: Colors.Black,
                    energy: 0.0f
                );
                SetCeilingLightsVisible(false);
                CorridorFlicker?.SetLightsSteady(false);
                break;
        }

        EmitSignal(SignalName.PhaseChanged, (int)CurrentPhase);
    }

    private void PrepareRuntimeEnvironment()
    {
        if (WorldEnv?.Environment is null)
        {
            return;
        }

        _runtimeEnv = (Godot.Environment)WorldEnv.Environment.Duplicate();
        if (_runtimeEnv.Sky is not null)
        {
            Sky dupSky = (Sky)_runtimeEnv.Sky.Duplicate();
            if (dupSky.SkyMaterial is ProceduralSkyMaterial procMat)
            {
                _runtimeSkyMat = (ProceduralSkyMaterial)procMat.Duplicate();
                dupSky.SkyMaterial = _runtimeSkyMat;
            }
            _runtimeEnv.Sky = dupSky;
        }

        WorldEnv.Environment = _runtimeEnv;
    }

    private void ConfigureSkyAndAmbient(
        Color skyTop,
        Color skyHorizon,
        Color groundHorizon,
        Color ambientColor,
        float ambientEnergy)
    {
        if (_runtimeSkyMat is not null)
        {
            _runtimeSkyMat.SkyTopColor = skyTop;
            _runtimeSkyMat.SkyHorizonColor = skyHorizon;
            _runtimeSkyMat.GroundHorizonColor = groundHorizon;
            _runtimeSkyMat.GroundBottomColor = groundHorizon.Darkened(0.35f);
        }

        if (_runtimeEnv is not null)
        {
            _runtimeEnv.AmbientLightSource = Godot.Environment.AmbientSource.Color;
            _runtimeEnv.AmbientLightColor = ambientColor;
            _runtimeEnv.AmbientLightEnergy = ambientEnergy;
        }
    }

    private void ConfigureSun(bool visible, Vector3 rotationDeg, Color color, float energy)
    {
        if (SunLight is null)
        {
            return;
        }

        SunLight.Visible = visible;
        SunLight.RotationDegrees = rotationDeg;
        SunLight.LightColor = color;
        SunLight.LightEnergy = energy;
    }

    private void SetCeilingLightsVisible(bool visible)
    {
        if (DayCeilingLights is null)
        {
            return;
        }

        DayCeilingLights.Visible = visible;
    }

    private void OnPlayerInventoryUpdated(bool hasAccessCard, bool hasLobbyKey)
    {
        if (hasLobbyKey && CurrentPhase != LightingPhase.Climax)
        {
            SetPhase(LightingPhase.Climax);
        }
    }
}