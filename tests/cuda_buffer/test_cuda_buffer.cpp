#include <sweet/Memory/CudaBuffer.hpp>
#include <complex>
#include <iostream>
#include <limits>
#include <type_traits>

static void require(bool condition) {
    if (!condition) throw std::runtime_error("CudaBuffer check failed");
}
template<class Error, class Function> void expectThrow(Function action) {
    try { action(); } catch (const Error&) { return; }
    throw std::runtime_error("Expected exception was not thrown");
}
int main() {
    static_assert(!std::is_copy_constructible<CudaBuffer<double>>::value);
    static_assert(std::is_nothrow_move_constructible<CudaBuffer<double>>::value);
    static_assert(std::is_same<decltype(std::declval<const CudaBuffer<double>&>().getData()), const double*>::value);
    {
        CudaBuffer<> empty;
        empty.upload(nullptr); empty.download(nullptr);
        require(empty.getSize()==0 && empty.getCapacity()==0 && !empty.getData());
        CudaBuffer buffer(std::size_t{3});
        const double input[]={1.25,2.5,-9.75}; double output[3]={};
        buffer.upload(input);
        const auto& view=buffer; view.download(output);
        for(int i=0;i<3;++i) require(input[i]==output[i]);
        require(buffer.getBytes()==sizeof(input));
        double patch=8; buffer.upload(&patch,1,1); buffer.download(output);
        require(output[0]==input[0] && output[1]==8 && output[2]==input[2]);
        expectThrow<std::invalid_argument>([&]{buffer.upload(nullptr);});
        expectThrow<std::invalid_argument>([&]{buffer.download(nullptr);});
        expectThrow<std::out_of_range>([&]{buffer.upload(input,2,2);});
        expectThrow<std::out_of_range>([&]{buffer.download(output,0,4);});
        expectThrow<std::length_error>([]{CudaBuffer<double> huge(std::numeric_limits<std::size_t>::max());});
        auto pointer=buffer.getData(); const auto calls=mock_cuda::allocationCalls;
        buffer.resize(2); buffer.resize(3); buffer.reserve(3);
        require(pointer==buffer.getData() && mock_cuda::allocationCalls==calls);
        buffer.reserve(8); require(buffer.getSize()==3 && buffer.getCapacity()==8);
        buffer.download(output); require(output[1]==8 && output[2]==input[2]);
        pointer=buffer.getData();
        mock_cuda::failAllocation=true;
        expectThrow<std::runtime_error>([&]{buffer.reserve(20);});
        mock_cuda::failAllocation=false;
        require(buffer.getData()==pointer && buffer.getCapacity()==8);
        const auto allocations=mock_cuda::allocations.size();
        mock_cuda::failCopy=true;
        expectThrow<std::runtime_error>([&]{buffer.reserve(20);});
        expectThrow<std::runtime_error>([&]{buffer.upload(input);});
        mock_cuda::failCopy=false;
        require(mock_cuda::allocations.size()==allocations && buffer.getData()==pointer);
        buffer.download(output); require(output[1]==8);
        CudaBuffer<double> moved(std::move(buffer));
        require(moved.getData()==pointer && buffer.getData()==nullptr && buffer.getSize()==0);
        CudaBuffer<double> assigned(2); assigned=std::move(moved);
        require(assigned.getData()==pointer && moved.getCapacity()==0);
        auto* self=&assigned; assigned=std::move(*self); require(assigned.getData()==pointer);
        assigned.clear(); require(assigned.getSize()==0 && assigned.getCapacity()==8);
        assigned.resize(2); require(assigned.getData()==pointer);
        assigned.release(); assigned.release(); require(assigned.getCapacity()==0 && !assigned.getData());
        CudaBuffer<std::complex<double>> spectral(2);
        std::complex<double> coefficients[]={{0.3,-0.2},{7,11}}, result[2];
        spectral.upload(coefficients); spectral.download(result);
        require(result[0]==coefficients[0] && result[1]==coefficients[1]);
    }
    require(mock_cuda::allocations.empty());
    std::cout << "PASS: typed transfers, const access, bounds, overflow, reuse, preservation, moves, rollback and cleanup\n";
}
