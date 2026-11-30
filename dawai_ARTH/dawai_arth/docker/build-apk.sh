#!/bin/sh
set -e
cd /project
# Write local.properties from environment (keys are optional).
{
  echo "sdk.dir=${ANDROID_HOME:-${ANDROID_SDK_ROOT:-/opt/android-sdk-linux}}"
  echo "ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY:-}"
  echo "OPENAI_API_KEY=${OPENAI_API_KEY:-}"
  echo "WISPR_FLOW_API_KEY=${WISPR_FLOW_API_KEY:-}"
} > local.properties
sh ./gradlew --no-daemon testDebugUnitTest assembleDebug
mkdir -p /out
cp app/build/outputs/apk/debug/*.apk /out/dawai-arth-debug.apk
echo "APK written to ./out/dawai-arth-debug.apk"
