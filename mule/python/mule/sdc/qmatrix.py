#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import numpy as np

from qmat import genQDeltaCoeffs
from qmat.qcoeff.collocation import Collocation

from mule.SWEETFileDict import SWEETFileDict

# Storage for diagonaly optimized QDelta matrices (legacy code)
OPT_COEFFS = {
    # Fun fact :
    # the sum of the diagonal coefficients that minimize the spectral radius of Q-Q_Delta is equal to :
    # 
    #                            nCoeffs/order
    # 
    # - nCoeffs : number of non-zeros coefficients
    # - order : collocation order
    #
    # In particular :
    # - GAUSS :       nCoeffs(M) = M,   order(M) = 2M   => sum = 1/2
    # - RADAU-LEFT :  nCoeffs(M) = M-1, order(M) = 2M-1 => sum = (M-1)/(2M-1)
    # - RADAU-RIGHT : nCoeffs(M) = M,   order(M) = 2M-1 => sum = M/(2M-1)
    # - LOBATTO :     nCoeffs(M) = M-1, order(M) = 2M-2 => sum = 1/2
    "QMQD": {
        2: {"GAUSS":
                [(0.105662, 0.394338),  # sum = 1/2
                 (0.394338, 0.105662)], # sum = 1/2
            "RADAU-LEFT":
                [(0.0, 0.333333)],      # sum = 1/3 -> (0, 1/3)
            "RADAU-RIGHT":
                [(0.166667, 0.5),       # sum = 2/3 -> (1/6, 1/2)
                 (0.666667, 0.0)],      # sum = 2/3 -> (2/3, 0)
            "LOBATTO":
                [(0.0, 0.5)]            # sum = 1/2 -> (0, 1/2)
            },
        3: {"GAUSS":
                [(0.037571, 0.166670, 0.295770),   # sum = 1/2
                 (0.156407, 0.076528, 0.267066),   # sum = 1/2
                 (0.267065, 0.076528, 0.156407),   # sum = 1/2
                 (0.295766, 0.166666, 0.037567)],  # sum = 1/2
            "RADAU-LEFT":
                [(0.0, 0.118350, 0.281650),        # sum = 2/5
                 (0.0, 0.322474, 0.077526)],       # sum = 2/5
            "RADAU-RIGHT":
                [(0.051682, 0.214981, 0.333333),   # sum = 3/5 -> (11/210, 3/14, 1/3)
                 (0.233475, 0.080905, 0.285619),   # sum = 3/5
                 (0.390077, 0.094537, 0.115385),   # sum = 3/5
                 (0.422474, 0.177525, 0.0)],       # sum = 3/5
            "LOBATTO":
                [(0.0, 0.166667, 0.333333),        # sum = 1/2
                 (0.0, 0.5, 0.0)],                 # sum = 1/2
            },
        4: {"GAUSS":
                [(0.077743, 0.044737, 0.155099, 0.222721),  # sum = 1/2
                 (0.131879, 0.039977, 0.121777, 0.204056),  # sum = 1/2
                 (0.163870, 0.108119, 0.043928, 0.184203),  # sum = 1/2
                 (0.204603, 0.122324, 0.040523, 0.132426)], # sum = 1/2
            "RADAU-LEFT":
                [(0.0, 0.053082, 0.147630, 0.227850),       # sum = 3/7
                 (0.0, 0.158930, 0.065439, 0.204202),       # sum = 3/7
                 (0.0, 0.241626, 0.068757, 0.118188),       # sum = 3/7
                 (0.0, 0.262554, 0.136489, 0.029530)],      # sum = 3/7
            "RADAU-RIGHT":
                [(0.179657, 0.047644, 0.134350, 0.209484),  # sum = 4/7
                 (0.243813, 0.054458, 0.117399, 0.156936),  # sum = 4/7
                 (0.273342, 0.152240, 0.036186, 0.110861),  # sum = 4/7
                 (0.303862, 0.196902, 0.070838, 0.0)],      # sum = 4/7
            "LOBATTO":
                [(0.0, 0.069096, 0.180900, 0.249998),       # sum = 1/2
                 (0.0, 0.225168, 0.063361, 0.211471),       # sum = 1/2
                 (0.0, 0.338774, 0.077899, 0.083337),       # sum = 1/2
                 (0.0, 0.361804, 0.138197, 0.0)],           # sum = 1/2
            },
        5: {"RADAU-RIGHT":
                [(0.193913, 0.141717, 0.071975, 0.018731, 0.119556),  # sum = 5/9
                 (0.205563, 0.143134, 0.036388, 0.073742, 0.10488),   # sum = 5/9
                 (0.176822, 0.124251, 0.031575, 0.084012, 0.142621)], # sum = 5/9
            "LOBATTO":
                [(0.0, 0.035130, 0.100594, 0.166059, 0.200594),  # ... you can do the math
                 (0.0, 0.115624, 0.046456, 0.149272, 0.186773),
                 (0.0, 0.179692, 0.046428, 0.108742, 0.164978),
                 (0.0, 0.252532, 0.132452, 0.029955, 0.085783)]
            },

        },
    "SPECK": {
        2: {"GAUSS":
                [(0.166667, 0.5),
             	 (0.5, 0.166667)],
            "RADAU-LEFT":
                [(0.0, 0.333333)],
            "RADAU-RIGHT":
                [(0.258418, 0.644949),
                 (1.074915, 0.155051)],
            "LOBATTO":
                [(0.0, 0.5)]
            },
        3: {"GAUSS":
                [(0.07672, 0.258752, 0.419774),
                 (0.214643, 0.114312, 0.339631),
                 (0.339637, 0.114314, 0.214647),
                 (0.419779, 0.258755, 0.076721)],
            "RADAU-RIGHT":
                [(0.10405, 0.332812, 0.48129),
                 (0.320383, 0.139967, 0.371668), # Winner for advection
                 (0.558747, 0.136536, 0.218466),
                 (0.747625, 0.404063, 0.055172)],
            "LOBATTO":
                [(0.0, 0.211325, 0.394338),
                 (0.0, 0.788675, 0.105662)]
            },
        },
    "NR": {
        2: {"GAUSS":
                [(0.25, 0.25)],
            "RADAU-LEFT":
                [(0.0, 0.333333)],
            "RADAU-RIGHT":
                [(0.416666, 0.25)],
            "LOBATTO":
                [(0.0, 0.5)],
            },
        3: {"GAUSS":
                [(0.152083, 0.279867, 0.198563),
                 (0.328062, 0.273704, 0.167562),
                 (0.177932, 0.470270, -0.043369)],
            "RADAU-LEFT":
                [(0.0, 0.220412, 0.179587)],
            "RADAU-RIGHT":
                [(0.331304, 0.229214, 0.248398),
                 (0.366962, 0.408431, 0.134487)],
            "LOBATTO":
                [(0.0, 0.333333, 0.166666)],
            },
        5: {"RADAU-RIGHT":
                [(0.328759, 0.345207, 0.352007, 0.265738, 0.040074),
                 (0.354490, 0.316147, 0.251464, 0.294285, 0.128222),
                 (0.351177, 0.299790, 0.300124, 0.255459, 0.165975)],
            "LOBATTO":
                [(0.0, 0.258511, 0.264935, 0.308452, 0.204955),
                 (0.0, 0.302692, 0.239282, 0.306889, 0.201339),
                 (0.0, 0.331331, 0.309104, 0.237257, 0.165573),
                 (0.0, 0.304966, 0.284686, 0.283417, 0.173670)]
            },
        },
        "ADAPT": {
            3: {"RADAU-RIGHT":
                [(0.6032189, 0.071476, 0.186304),
                 (0.8616106, 0.341044, -0.02394),]
            },
            5: {"RADAU-RIGHT":
                [(0.060094, 0.026725, 0.068137, 0.113716, 0.141697),
                 (-0.262690, 0.053929, 0.089201, 0.127347, 0.153412),
                 (-0.023117, 0.113279, 0.011166, 0.078374, 0.115008),]
            }
        }
    }

# Coefficient allowing A-stability with prolongation=True (legacy code)
WEIRD_COEFFS = {
    "GAUSS":
        {2: (0.5, 0.5)},
    "RADAU-RIGHT":
        {2: (0.5, 0.5)},
    "RADAU-LEFT":
        {3: (0.0, 0.5, 0.5)},
    "LOBATTO":
        {3: (0.0, 0.5, 0.5)}}


def getSetup(
    nNodes:int=4, nodeType:str="RADAU-RIGHT", nIter:int=4, 
    qDeltaImplicit:str="BE", qDeltaExplicit:str="FE",
    preSweep:str="COPY", postSweep:str="LASTNODE",
    qDeltaInitial:str="BE", nodeDistr:str="LEGENDRE"
    )-> SWEETFileDict:
    """
    Generate SWEETFileDict for one given SDC setup

    Parameters
    ----------
    nNodes : int, optional
        Number of nodes.
    nodeType : str, optional
        Quadrature type for the nodes, can be "GAUSS", "LOBATTO", "RADAU-RIGHT" or "RADAU-LEFT". 
    nIter : int, optional
        Number of iterations (sweeps).
    qDeltaImplicit : str, optional
        Base (implicit) sweep for SDC. Can be "BE", "BEPAR", "LU", ... (see https://qmat.readthedocs.io/en/latest/api/qmat/qdelta/index.html).
        Can also be a list, then it is changed for each sweep, keeping the last given value 
        for the last sweep if the list has less elements than nIter
    qDeltaExplicit : str, optional
        Explicit sweep (when used for IMEX SDC). Can be "FE", "PIC", ... (see https://qmat.readthedocs.io/en/latest/api/qmat/qdelta/index.html). 
    preSweep : str, optional
        The way the tendencies are initialized before the first sweep. Can be :

        - COPY : use the time-step initial solution to evaluate the tendencies,
          and copy those tendencies for each nodes.
        - QDELTA : use the QDelta matrices to compute one IMEX update between the nodes 
          and evaluate the tendencies from those solutions. Implicit term use a
          QDelta matrix provided by qDeltaInitial argument, while the explicit term
          uses the QDelta matrix provided by qDeltaExplicit argument
        - ZEROS : initialize node solutions with zeros, and compute tendencies with this

    postSweep : str, optional
        The way the end step solution is computed, can be :

        - LASTNODE : use the last node solution
        - QUADRATURE : use a collocation update with the quadrature rule (weights) 
        - INTERPOLATION : use interpolation between the nodes solution (require storage)

    qDeltaInitial : str, optional
        Diagonal sweep used if diagonal=True and initialSweepType=QDELTA, must be a diagonal sweep.
    nodeDistr : str, optional
        Node distribution.
        
    Example
    -------
    >>> # Settings for Fast Wave Slow Wave IMEX SDC
    >>> paramsSDC = genSetup()
    >>> # Settings for Optimized Parallel SDC
    >>> paramsSDC = genSetup(
    >>>     qDeltaImplicit="MIN-SR-NS", qDeltaExplicit="PIC",
    >>>     initialSweepType="QDELTA", qDeltaInitial="BEPAR")

    Returns
    -------
    out : SWEETFileDict
        The SDC parameters and coefficients, with the following keys :
            
        - nodes : nd.1darray(M)
            Node values (between [0, 1]).
        - weights : nd.1darray(M)
            Weight values.
        - qMatrix : nd.2darray(M,M)
            Q matrix coefficients (zero-to-node formulation).
        - sMatrix : nd.2darray(M,M)
            S matrix coefficients (node-to-node formulation).
        - hMatrix : nd.2darray(M,M)
            H matrix coefficients (end-point interpolation).
        - qDeltaI : nd.2darray(nIter,M,M)
            Implicit sweep coefficients for each sweep.
        - qDeltaE : nd.2darray(M,M)
            Explicit sweep coefficients.
        - dtauE : nd.1darray(M)
            Explicit dtau coefficients.
        - qDelta0 : nd.2darray(M,M)
            Initial sweep coefficients (for implicit term).
        - dtauI : nd.1darray(M)
            Initial dtau coefficients (for implicit term).
        - preSweep : str
            Type of pre sweep.
        - postSweep : str
            Type of post sweep.
        - diagonal : int
            1 if diagonal SDC, 0 else.
        - ordeI : int
            Theoretical order for the implicit part
        - orderE : int
            Theoretical order for the explicit part
        - idString : str
            Unique string identifier for the SDC configuration.
    """

    assert nIter >= 0, "nIter needs to be 0 or positive"
    if nodeType in ['GAUSS', 'RADAU-LEFT'] and postSweep == 'LASTNODE':
        raise ValueError(f'nodeType={nodeType} with postSweep=LASTNODE does not exist')

    coll = Collocation(nNodes=nNodes, nodeType=nodeDistr, quadType=nodeType)
    nodes, weights, qMatrix, sMatrix, hCoeffs = \
        coll.nodes, coll.weights, coll.Q, coll.S, coll.hCoeffs

    M = nodes.shape[0]
    assert M == nNodes, "size of produced matrix not consistent with required number of nodes"

    qDeltaParams = dict(
        # for algebraic types (LU, ...)
        Q=qMatrix,
        # for MIN intables, MIN-SR-S, ...
        nNodes=M,
        nodeType=nodeType,
        quadType=nodeDistr,
        # for time-stepping types, MIN-SR-NS, ...
        nodes=nodes,
    )
    if isinstance(qDeltaImplicit, (list, tuple)):
        qDeltaImplicit = qDeltaImplicit[:max(1, nIter)]
    qDeltaI = genQDeltaCoeffs(qDeltaImplicit, nSweeps=max(1, nIter), **qDeltaParams)
    if isinstance(qDeltaImplicit, (list, tuple)):
        qDeltaImplicit = '+'.join(qDeltaImplicit)
    qDeltaE, dtauE = genQDeltaCoeffs(qDeltaExplicit, dTau=True, **qDeltaParams)
    qDelta0, dtau0 = genQDeltaCoeffs(qDeltaInitial, dTau=True, **qDeltaParams)

    tau = np.zeros(M+2)
    tau += np.nan  # For debugging
    tau[0] = 0
    tau[1:M+1] = nodes
    tau[M+1] = 1

    deltaTau = np.zeros(M+1)
    deltaTau += np.nan  # For debugging
    deltaTau[0] = nodes[0]
    deltaTau[1:M] = nodes[1:M] - nodes[:M-1]
    deltaTau[M] = 1.0-nodes[-1]

    idString = f"M{nNodes}_{nodeType}_{nodeDistr}_K{nIter}_{qDeltaImplicit}_{qDeltaExplicit}"
    
    # Pre sweep description
    idString += f'_{preSweep}'
    if preSweep == "QDELTA":
        idString += f"-{qDeltaInitial}"

    # Post sweep description
    idString += f'_{postSweep}'

    # Wether of not diagonal SDC
    diagonal = 1
    for qMat in [qDelta0, *qDeltaI, qDeltaE]:
        # as soon as one matrix is not diagonal, return false
        if not np.all(np.diag(np.diag(qMat)) == qMat):
            diagonal = 0
            break

    # Compute order of this SDC configuration
    orderI, orderE = getSDCOrders(
        M, nodeType, nodeDistr, preSweep, postSweep, nIter,
        qDeltaImplicit, qDeltaExplicit, qDeltaInitial
    )
    
    return SWEETFileDict(initDict={
        # Collocation parameters
        "tauNodes": nodes,
        "tau": tau,
        "deltaTau": deltaTau,
        "weights": weights,
        "qMatrix": qMatrix,
        "sMatrix": sMatrix,
        "hCoeffs": hCoeffs,
        # SDC parameters
        "qDeltaI": qDeltaI,
        "qDeltaE": qDeltaE,
        "dtauE": dtauE,
        "qDelta0": qDelta0,
        "dtau0": dtau0,
        "preSweep": preSweep,
        "postSweep": postSweep,
        "nIter": nIter,
        # SDC description variables
        "diagonal": diagonal,
        "orderI": orderI,
        "orderE": orderE,
        "idString": idString,
    })
    
def getSetupFromString(idString:str):
    try:
        params = idString.split('_')
        nNodes, nodeType, nodeDistr, nIter, qDeltaImplicit, qDeltaExplicit, preSweep, postSweep = params
        
        assert nNodes.startswith('M')
        nNodes = int(nNodes[1:])
        assert nIter.startswith('K')
        nIter = int(nIter[1:])

        qDeltaInitial = 'BE'
        if preSweep.startswith('QDELTA'):
            qDeltaInitial = preSweep.replace('QDELTA-', '')

        qDeltaImplicit = qDeltaImplicit.split('+')
        if len(qDeltaImplicit) == 1:
            qDeltaImplicit = qDeltaImplicit[0]

        return getSetup(
            nNodes=nNodes, nodeType=nodeType, nodeDistr=nodeDistr, nIter=nIter, 
            qDeltaImplicit=qDeltaImplicit, qDeltaExplicit=qDeltaExplicit,
            preSweep=preSweep, postSweep=postSweep, qDeltaInitial=qDeltaInitial)

    except Exception:
        raise ValueError(f'{idString} is not a valid idString for generic SDC')
    

def getSDCOrders(
        M, nodeType, nodeDistr, preSweep, postSweep, nIter,
        qDeltaImplicit, qDeltaExplicit, qDeltaInitial
    ):
    qDeltaImplicit = qDeltaImplicit.split('+')
    if len(qDeltaImplicit) == 1:
        qDeltaImplicit = qDeltaImplicit[0]

    # Determine maximum order of the collocation problem
    maxOrder = 0
    if nodeDistr == 'LEGENDRE':
        if nodeType == 'GAUSS':
            maxOrder = 2*M
        elif nodeType.startswith('RADAU'):
            maxOrder = 2*M-1
        else:   # LOBATTO
            maxOrder = 2*M-2
    else:
        if nodeType in ['GAUSS', 'LOBATTO']:
            maxOrder = M + (M % 2)
        else:
            maxOrder = M
    # -- take into account post-sweep
    if nodeType in ['GAUSS', 'RADAU-LEFT'] and postSweep == 'INTERPOLATION':
        maxOrder = M-1

    # Order of SDC
    # -- implicit part
    orderI = 0
    if preSweep == 'QDELTA':
        if qDeltaInitial in ['BEPAR', 'BE']:
            orderI += 1
        elif qDeltaInitial in ['TRAPAR', 'TRAP']:
            orderI += 2
    if nIter > 0:
        # first sweep
        if qDeltaImplicit in ['TRAPAR', 'TRAP']:
            orderI += 2
        else:
            orderI += 1
        # rest of sweeps
        orderI += nIter-1


    # -- explicit part
    orderE = 0
    if preSweep == "QDELTA":
        if qDeltaExplicit == "FE":
            orderE += 1
    if nIter > 0:
        orderE += nIter
    # -- post sweep
    if postSweep == "QUADRATURE":
        orderI += 1
        orderE += 1
    # -- caping by max order
    orderI = min(maxOrder, orderI)
    orderE = min(maxOrder, orderE)

    # Edge cases
    if qDeltaImplicit == "TRAP" and nIter == 2 and preSweep == "COPY":
        orderI += 1
    if nodeType == "RADAU-LEFT" and nodeDistr == "EQUID" and postSweep == "INTERPOLATION":
        if nIter == 0:
            if preSweep == "QDELTA" and qDeltaInitial == "BE" and M == 1:
                orderI = 2
            if preSweep == "QDELTA" and qDeltaInitial in ["BE", "BEPAR"] and M == 2:
                orderI = 2
        if nIter == 1:
            if preSweep in ["COPY", "ZEROS"] and qDeltaImplicit in ["BE", "BEPAR"] and M <= 2:
                orderI = 2
    if nodeType == "RADAU-RIGHT" and postSweep == "LASTNODE":
        if preSweep == "QDELTA" and qDeltaInitial in ["TRAP", "TRAPAR"]:
            if M == 1 and nIter == 0:
                orderI = 2
            if M == 2 and nodeDistr == "LEGENDRE" and nIter == 1 and qDeltaImplicit == "DNODES-3":
                orderI = 4
            if M == 3 and nodeDistr == "EQUID" and nIter == 1 and qDeltaImplicit == "DNODES-3":
                orderI = 4

    return orderI, orderE


# Alias
getParamsSDC = getSetup