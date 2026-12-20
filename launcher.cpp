#include <Python.h>

int main(int argc, char **argv) {
    PyConfig config;
    PyConfig_InitIsolatedConfig(&config);
    config.write_bytecode = 0;
    config.parse_argv = 0;
    auto home = PyConfig_SetBytesString(&config, &config.home, PYROOT);
    if (PyStatus_Exception(home)) Py_ExitStatusException(home);
    auto status = PyConfig_SetBytesArgv(&config, argc, argv);
    if (!PyStatus_Exception(status)) status = Py_InitializeFromConfig(&config);
    PyConfig_Clear(&config);
    if (PyStatus_Exception(status)) Py_ExitStatusException(status);
    int rc = PyRun_SimpleString(R"PY(
import sys, tempfile, zipfile
with tempfile.TemporaryDirectory(prefix='f1man-') as folder:
    with zipfile.ZipFile('/proc/self/exe') as archive:
        archive.extractall(folder)
    sys.path.insert(0,folder)
    import standalone
    standalone.main()
)PY");
    return Py_FinalizeEx() < 0 || rc != 0;
}
