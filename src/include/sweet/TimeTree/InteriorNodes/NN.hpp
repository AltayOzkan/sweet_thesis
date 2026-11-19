#define ENABLE_NN_PYTHON 0

#ifndef INCLUDE_SWEET_TIMETREE_INTERIORNODES_NN_HPP
#define INCLUDE_SWEET_TIMETREE_INTERIORNODES_NN_HPP
#include <sweet/Data/GenericContainer/Base.hpp>
#include <sweet/Shacks/Dictionary.hpp>
#include <sweet/TimeTree/TimeTree_Node_InteriorHelper.hpp>
#include <vector>
#include <string>
#include <sweet/Data/Sphere2D/Config.hpp>
#include <programs/PDE_SWESphere2D/DataContainer/Simulation.hpp>


#if ENABLE_NN_PYTHON
    #include <Python.h>
    #include <pybind11/pybind11.h>
    #include <pybind11/numpy.h>
    namespace py = pybind11;
#endif

using PDE_SWESphere2D::DataContainer::Simulation;

namespace sweet {
namespace TimeTree {
namespace InteriorNodes {

class NN : public TimeTree_Node_InteriorHelper<NN>
{
public:
    NN()
    {
        setEvalAvailable(EVAL_INTEGRATION);

        #if ENABLE_NN_PYTHON

        if (!Py_IsInitialized())
            Py_Initialize();
        #endif
    }

    ~NN()
    {
        #if ENABLE_NN_PYTHON
        if (Py_IsInitialized())
            Py_Finalize();
        #endif
    }

    NN(const NN &i_src) : TimeTree_Node_InteriorHelper<NN>(i_src) {}

    const std::vector<std::string> getNodeNames() override
    {
        return {"nn", "NN"};
    }

    bool setupTreeNodeByFunction(
        std::shared_ptr<sweet::TimeTree::TimeTreeIR::Function> &i_function,
        sweet::TimeTree::TimeTreeIR_2_TimeTreeNodes &i_tsAssemblation) override
    {
        for (auto &arg : i_function->arguments)
        {
            if (arg->argType == sweet::TimeTree::TimeTreeIR::Argument::ARG_TYPE_FUNCTION)
            {
                if (_timeTreeNodes.size() == 1)
                    return error.set("Only one child (e.g. ERK) is supported");

                    _timeTreeNodes.push_back(std::shared_ptr<sweet::TimeTree::TimeTree_Node_Base>());
                    i_tsAssemblation.assembleTimeTreeNodeByFunction(arg->function, _timeTreeNodes.back());
                ERROR_CHECK_WITH_FORWARD_AND_COND_RETURN_BOOLEAN(i_tsAssemblation);
            }
            else if (arg->argType == sweet::TimeTree::TimeTreeIR::Argument::ARG_TYPE_VALUE)
            {
                if (!_timeTreeNodes.empty())
                    return error.set("Only one child (e.g. ERK) is supported");

                    _timeTreeNodes.push_back(std::shared_ptr<sweet::TimeTree::TimeTree_Node_Base>());
                    i_tsAssemblation.assembleTimeTreeNodeByName(arg->value, _timeTreeNodes.back());
                ERROR_CHECK_WITH_FORWARD_AND_COND_RETURN_BOOLEAN(i_tsAssemblation);
            }
            else
            {
                return error.set("Unsupported argument type");
            }
        }
        return _setupArgumentInternals();
    }

    bool setupConfigAndForwardTimeStepperEval(
        const sweet::Data::GenericContainer::ConfigBase &i_deTermConfig,
        TIME_STEPPER_TYPES i_evalType,
        TimeTree_Node_Base::EvalFun *o_timeStepper) override
    {
        _helperSetupConfigAndForwardTimeStepperEval(i_deTermConfig, i_evalType, o_timeStepper, EVAL_INTEGRATION);
        ERROR_CHECK_WITH_FORWARD_AND_COND_RETURN_BOOLEAN(*this);
        return true;
    }

    std::shared_ptr<TimeTree_Node_Base> getInstanceCopy() override
    {
        return std::make_shared<NN>(*this);
    }

private:
    bool _setupArgumentInternals()
    {
        if (_timeTreeNodes.empty())
            return error.set("NN node: need at least one sub-node (e.g. ERK)");

        ERROR_CHECK_WITH_FORWARD_AND_COND_RETURN_BOOLEAN(*_timeTreeNodes[0]);
        return true;
    }

/*Time Integration: u(t) -> u(t+Δt) using ERK + Neural Network*/
   bool _eval_integration(
        const sweet::Data::GenericContainer::Base &i_U,
        sweet::Data::GenericContainer::Base &o_U,
        double i_simulationTime
    ) override
    {
        SWEET_ASSERT(_timeTreeNodes[0] != nullptr);

        // Step 1: Perform ERK integration
        bool retVal = evalTimeStepper(i_U, o_U, i_simulationTime);
        if (!retVal)
            return error.set("NN node: ERK integration failed");

        #if ENABLE_NN_PYTHON
        // Step 2: Convert input and output data to Python objects
        PyObject* i_U_python = i_U.to_python();
        PyObject* o_U_python = o_U.to_python();

        if (!i_U_python || !o_U_python)
        {
            std::cerr << "[NN node] Failed to convert data to Python object" << std::endl;
            return false;
        }

        // Step 3: Call the Python function
        if (!_callPythonTrain(i_simulationTime, i_U, i_U_python, o_U_python))
        {
            std::cerr << "[NN node] _callPythonTrain() failed" << std::endl;
            return false;
        }
        #endif


        return true;
    }



#if ENABLE_NN_PYTHON
    bool _callPythonTrain(
        double t,
        const sweet::Data::GenericContainer::Base &i_U,
        PyObject* i_U_python,
        PyObject* o_U_python
    )
    {
        //config
        const auto& U = dynamic_cast<const Simulation&>(i_U);
        const auto* cfg = U.vrt.sphere2DDataConfig;
    
        //file_info
        PyObject* py_file_info = PyDict_New();
        PyDict_SetItemString(py_file_info, "modes_n_max", PyLong_FromLong(cfg->spectral_modes_n_max));
        PyDict_SetItemString(py_file_info, "modes_m_max", PyLong_FromLong(cfg->spectral_modes_m_max));
        PyDict_SetItemString(py_file_info, "grid_type", PyUnicode_FromString("GAUSSIAN"));
        PyDict_SetItemString(py_file_info, "anti_aliasing", PyBool_FromLong(0));
    

        //PyObject *sysPath = PySys_GetObject("path");
        //PyList_Append(sysPath, PyUnicode_FromString("../../../..")); 
        
        PyObject* sysPath = PySys_GetObject("path");
	PyList_Insert(sysPath, 0, PyUnicode_FromString("."));   

	PyList_Insert(sysPath, 0, PyUnicode_FromString(".."));


    
        PyObject *pModule = PyImport_ImportModule("MachineLearning.python_NN");

        if (!pModule)
        {
            PyErr_Print();
            std::cerr << "[NN node] Failed to import python_NN.py" << std::endl;
            return false;
        }
    
        PyObject *pyFunc = PyObject_GetAttrString(pModule, "gen_database");
        if (!pyFunc || !PyCallable_Check(pyFunc))
        {
            PyErr_Print();
            std::cerr << "[NN node] gen_database() not found or not callable" << std::endl;
            Py_XDECREF(pyFunc);
            Py_DECREF(pModule);
            return false;
        }
    
        PyObject* py_t = PyFloat_FromDouble(t);
        PyObject* args = PyTuple_Pack(4, py_t, i_U_python, o_U_python, py_file_info);
    
        PyObject* pResult = PyObject_CallObject(pyFunc, args);
    
        Py_DECREF(args);
        Py_DECREF(py_t);
        Py_XDECREF(pyFunc);
        Py_DECREF(pModule);
        Py_DECREF(i_U_python);
        Py_DECREF(o_U_python);
    
        if (!pResult)
        {
            PyErr_Print();
            std::cerr << "[NN node] gen_database() call failed" << std::endl;
            return false;
        }
    
        Py_DECREF(pResult);
        return true;
    }
    
#endif
    };

}}}

#endif
