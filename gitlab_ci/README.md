# Gitlab CI for SWEET

We use a continuous integration (CI) to run various tests under various environments.
This targets to improve the compatibility across different systems and typically also leads to various other benefits such as better coding style, less error-prone code, etc.

## Trigger all CI tests on Gitlab

Go to the [SWEET Gitlab Pipeline page](https://gitlab.inria.fr/sweet/sweet/-/pipelines), and click on the `New pipeline`. Choose the branch you wanna test (or tag), and then `New pipeline`.

> No need to add a variable or a file, you can leave the `Variables` field as it is.

Once triggered, all the tests can be monitored from the [Pipeline Page](https://gitlab.inria.fr/sweet/sweet/-/pipelines)

📣 You can also trigger the full CI tests pipeline using the following script :

```bash
$ mule.gitlab_ci.start_ci_pipeline_with_docker_build
```

> 💡 Don't be confused by the name, it does not trigger any docker image build, just the full CI tests using the existing docker images stored on the [Gitlab Container Registry](https://gitlab.inria.fr/sweet/sweet/container_registry?orderBy=CREATED&sort=desc)

## Docker images fo CI tests

All CI tests are run using a base `local_software` installation within docker images stored in the [Gitlab Container Registry](https://gitlab.inria.fr/sweet/sweet/container_registry?orderBy=CREATED&sort=desc). 
Those are build using the source version of the [`docker-build` branch](https://gitlab.inria.fr/sweet/sweet/-/tree/docker-build).

### Local docker tests

For development/testing purpose, you can generate those images locally on your system with 

```bash
$ ./dockerfiles_build_all.sh
```

which will generate all docker images defined in the [`dockerfiles`](./dockerfiles/) folder with a `mule/` tag prefix.
Then you can run all tests on those docker images using 

```bash
$ ./run_test_scripts_docker_all.sh
```

which will run all tests defined in [`test_scripts_docker`](./test_scripts_docker), or you can also run only the one(s) you want by hand using the scripts in there.

### Updating the docker images

When a modification is done on the `local_software` scripts (new package, script update, or else ...), 
then the [docker images for CI](https://gitlab.inria.fr/sweet/sweet/container_registry?orderBy=CREATED&sort=desc) must be updated so the CI tests can take those modification into account.

This can be done by **pushing on the `docker-build` branch** (single commit or a merge request), 
which will trigger an automatic CI update of the docker images.

> ⚠️ To ensure backward compatibility, once the images are updated, you should trigger a new CI pipeline test on the `main` branch to ensure that nothing got broken.

### Development branch requiring a docker update

If, when developing on a separate branch, you need to update some scripts in `local_software`, then you need to update the docker images from your own branch.
Since merging your development branch into `docker-build` is not recommended (if anything goes wrong), then you should locally re-build all images and push them 
to the Gitlab Container Registry.

For that, create a `_config.py` file in this folder, with this content :

```py
CONFIG = {
    "REF_BRANCH": {yourDevBranch},
    "IMAGE_REGISTRY": "registry.gitlab.inria.fr/sweet/sweet/sources"
}
```

and then re-generate all docker script with

```bash
$ ./setup.sh
```

This will re-generate the full docker image build, that you can trigger with :

```bash
$ ./docker_system_prune_all.sh  # cleaning, just in case you already had local images
$ ./dockerfiles_build_all.sh
```

Then, you can connect your local docker to the Gitlab registry and push all generated image :

```bash
$ docker login registry.gitlab.inria.fr
$ ./dockerfiles_push_all.sh
```

> ⚠️ Don't commit and push your local changes in the [`dockerfiles`] folder !

Once all images are pushed, [trigger the full pipeline tests on your branch](#trigger-all-ci-tests-on-gitlab)
and reset the `dockerfiles` files :

```bash
$ git checkout -- ./dockerfiles
```

Then if all CI test pass, trigger a full CI test on the `main` branch to check images backward compatibility
and open your merge request. Once your branch is merged into master (and CI test pass after that),
merge the `main` branch into `docker-build`.


## Further reading

Further information basically just to setup the CI system : https://inria-ci.gitlabpages.inria.fr/doc/page/gitlab/

Internal documentation on how to install the docker INRIA runners : [INSTALL.md](./INSTALL.md) 

