@echo off
set "BASE_DIR=%~dp0"
set "SRC_DIR=%BASE_DIR%qwindowkit-main"
set "INSTALL_BASE=%BASE_DIR%install_qwk"
set "BUILD_BASE=%BASE_DIR%build_qwk"

:: --- Release ---
echo Building Release...
if not exist "%BUILD_BASE%\release" mkdir "%BUILD_BASE%\release"
cd /d "%BUILD_BASE%\release"
cmake -DCMAKE_PREFIX_PATH=G:/LYSDK/qt6.92/release ^
      -DCMAKE_INSTALL_PREFIX="%INSTALL_BASE%/release" ^
      -DQWINDOWKIT_BUILD_QUICK=TRUE ^
      -DQWINDOWKIT_BUILD_STATIC=ON ^
      -DCMAKE_MSVC_RUNTIME_LIBRARY="MultiThreaded" ^
      -DCMAKE_POLICY_DEFAULT_CMP0091=NEW ^
      -DCMAKE_EXE_LINKER_FLAGS_RELEASE="/DEBUG /OPT:REF /OPT:ICF" ^
      -DCMAKE_SHARED_LINKER_FLAGS_RELEASE="/DEBUG /OPT:REF /OPT:ICF" ^
      -G "Visual Studio 18 2026" "%SRC_DIR%"

cmake --build . --parallel --config Release
cmake --install . --config Release

:: --- Debug ---
echo Building Debug...
if not exist "%BUILD_BASE%\debug" mkdir "%BUILD_BASE%\debug"
cd /d "%BUILD_BASE%\debug"
cmake -DCMAKE_PREFIX_PATH=G:/LYSDK/qt6.92/debug ^
      -DCMAKE_INSTALL_PREFIX="%INSTALL_BASE%/debug" ^
      -DQWINDOWKIT_BUILD_QUICK=TRUE ^
      -DQWINDOWKIT_BUILD_STATIC=ON ^
      -DCMAKE_MSVC_RUNTIME_LIBRARY="MultiThreadedDebug" ^
      -DCMAKE_POLICY_DEFAULT_CMP0091=NEW ^
      -G "Visual Studio 18 2026" "%SRC_DIR%"

cmake --build . --parallel --config Debug
cmake --install . --config Debug

cd /d "%BASE_DIR%"
echo Done.


