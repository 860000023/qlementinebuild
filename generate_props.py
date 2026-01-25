import os

def generate_props():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define relative paths from the script's location
    qwk_install_rel = "install_qwk"
    qlementine_install_rel = "install_qlementine"
    
    # Full absolute paths
    qwk_base = os.path.join(base_dir, qwk_install_rel).replace('\\', '/')
    qlementine_base = os.path.join(base_dir, qlementine_install_rel).replace('\\', '/')
    
    props_content = f'''<?xml version="1.0" encoding="utf-8"?>
<Project ToolsVersion="4.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <ImportGroup Label="PropertySheets" />
  <PropertyGroup Label="UserMacros">
    <QWindowKitInstallDir>{qwk_base}</QWindowKitInstallDir>
    <QlementineInstallDir>{qlementine_base}</QlementineInstallDir>
  </PropertyGroup>
  
  <ItemDefinitionGroup>
    <ClCompile>
      <AdditionalIncludeDirectories>$(QWindowKitInstallDir)/release/include;$(QWindowKitInstallDir)/release/include/QWindowKit;$(QlementineInstallDir)/release/include;%(AdditionalIncludeDirectories)</AdditionalIncludeDirectories>
    </ClCompile>
  </ItemDefinitionGroup>

  <ItemDefinitionGroup Condition="'$(Configuration)'=='Debug'">
    <ClCompile>
      <AdditionalIncludeDirectories>$(QWindowKitInstallDir)/debug/include;$(QWindowKitInstallDir)/debug/include/QWindowKit;$(QlementineInstallDir)/debug/include;%(AdditionalIncludeDirectories)</AdditionalIncludeDirectories>
    </ClCompile>
    <Link>
      <AdditionalLibraryDirectories>$(QWindowKitInstallDir)/debug/lib;$(QlementineInstallDir)/debug/lib;%(AdditionalLibraryDirectories)</AdditionalLibraryDirectories>
      <AdditionalDependencies>QWKCored.lib;QWKWidgetsd.lib;QWKQuickd.lib;qlementine_debug.lib;%(AdditionalDependencies)</AdditionalDependencies>
    </Link>
  </ItemDefinitionGroup>

  <ItemDefinitionGroup Condition="'$(Configuration)'=='Release'">
    <ClCompile>
      <AdditionalIncludeDirectories>$(QWindowKitInstallDir)/release/include;$(QWindowKitInstallDir)/release/include/QWindowKit;$(QlementineInstallDir)/release/include;%(AdditionalIncludeDirectories)</AdditionalIncludeDirectories>
    </ClCompile>
    <Link>
      <AdditionalLibraryDirectories>$(QWindowKitInstallDir)/release/lib;$(QlementineInstallDir)/release/lib;%(AdditionalLibraryDirectories)</AdditionalLibraryDirectories>
      <AdditionalDependencies>QWKCore.lib;QWKWidgets.lib;QWKQuick.lib;qlementine.lib;%(AdditionalDependencies)</AdditionalDependencies>
    </Link>
  </ItemDefinitionGroup>

  <ItemGroup>
    <BuildMacro Include="QWindowKitInstallDir">
      <Value>$(QWindowKitInstallDir)</Value>
    </BuildMacro>
    <BuildMacro Include="QlementineInstallDir">
      <Value>$(QlementineInstallDir)</Value>
    </BuildMacro>
  </ItemGroup>
</Project>
'''

    output_path = os.path.join(base_dir, "LYSDK_Imports.props")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(props_content)
    
    print(f"Generated property sheet at: {output_path}")

if __name__ == "__main__":
    generate_props()
