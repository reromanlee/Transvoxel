#if UNITY_EDITOR
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace reromanlee.Transvoxel.ContinuousIntegration
{
    internal static class EnsureUrpPipeline
    {
        private static UniversalRenderPipelineAsset activePipeline;
        private static UniversalRendererData activeRendererData;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetOnSubsystemRegistration()
        {
            activePipeline = null;
            activeRendererData = null;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        private static void ConfigureBeforeSceneLoad()
        {
            if (GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset)
            {
                return;
            }

            activeRendererData = ScriptableObject.CreateInstance<UniversalRendererData>();
            activeRendererData.hideFlags = HideFlags.HideAndDontSave;

            activePipeline = UniversalRenderPipelineAsset.Create(activeRendererData);
            activePipeline.hideFlags = HideFlags.HideAndDontSave;

            GraphicsSettings.defaultRenderPipeline = activePipeline;
            QualitySettings.renderPipeline = activePipeline;
        }
    }
}
#endif
