# Revit 2027.2 add-in bridge (planned adapter project)

Target framework: `net10.0-windows`; use Revit 2027.2 `RevitAPI.dll` and `RevitAPIUI.dll` from the installed product directory. Install .NET SDK 10.0.100 or compatible .NET 10 SDK and the Revit 2027.2 SDK.

The add-in must implement `IExternalApplication`, register an `ExternalEvent` handler, and expose a loopback-only IPC endpoint. The IPC listener must only enqueue validated requests; it must never touch `Document`, `Element`, `FilteredElementCollector`, or `Transaction` from its listener thread. The `IExternalEventHandler.Execute(UIApplication)` method performs Revit API work on Revit's API context.

This folder is an architecture scaffold, not a compiled or installed add-in. Compile and validate against the exact local Revit 2027.2 assemblies before deployment.
