/*
 * ShackSDC.hpp
 */

#ifndef INCLUDE_SWEET_SDC_SHACK_HPP
#define INCLUDE_SWEET_SDC_SHACK_HPP

#include <string>
#include <iostream>
#include <sweet/Dict/Dict.hpp>
#include <sweet/Shacks/Base.hpp>
#include <sweet/Tools/ProgramArguments.hpp>

namespace sweet {
namespace SDC {

/*!
 * \brief Shack for SDC
 */
class Shack	:
		public sweet::Shacks::Base
{
public:
	std::string fileName;

	/// Whether or not activate time parallelization
	bool runParallel;

	/// Default parameters for SDC shack
	Shack(){
		runParallel = false;
	}

	void printProgramArguments(const std::string& i_prefix = "") override
	{
		std::cout << std::endl;
		std::cout << "SDC option:" << std::endl;
		std::cout << "	--sdc-file 	   [path]  SDC parameters in Dict format" << std::endl;
		std::cout << "	--sdc-parallel [bool]  wether or not activate time parallelization" << std::endl;
		std::cout << std::endl;
	}

	bool processProgramArguments(sweet::Tools::ProgramArguments &i_pa) override
	{
		i_pa.getArgumentValueByKey("--sdc-parallel", runParallel);
		
		i_pa.getArgumentValueByKey("--sdc-file", fileName);

		return error.forwardWithPositiveReturn(i_pa.error);
	}

	void printShack(
		const std::string& i_prefix = ""
	) override
	{
		std::cout << std::endl;
		std::cout << "SDC:" << std::endl;
		std::cout << " + parallel: " << runParallel << std::endl;
		std::cout << std::endl;
	}
};


}}


#endif
