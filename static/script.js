/* =========================
   THREE.JS BACKGROUND
========================= */

const canvas = document.querySelector("#bg");

if (typeof THREE !== "undefined" && canvas) {

    const scene = new THREE.Scene();

    const camera = new THREE.PerspectiveCamera(
        75,
        window.innerWidth / window.innerHeight,
        0.1,
        1000
    );

    const renderer = new THREE.WebGLRenderer({
        canvas: canvas,
        alpha: true,
        antialias: true
    });

    renderer.setSize(window.innerWidth, window.innerHeight);

    renderer.setPixelRatio(
        Math.min(window.devicePixelRatio, 2)
    );

    camera.position.z = 5;


    // PARTICLES

    const geometry = new THREE.BufferGeometry();

    const count = 1500;

    const positions = new Float32Array(count * 3);

    for (let i = 0; i < count * 3; i++) {

        positions[i] = (Math.random() - 0.5) * 15;

    }

    geometry.setAttribute(
        "position",
        new THREE.BufferAttribute(positions, 3)
    );


    const material = new THREE.PointsMaterial({

        color: 0x00e5ff,
        size: 0.025,
        transparent: true,
        opacity: 0.8

    });


    const particles = new THREE.Points(
        geometry,
        material
    );

    scene.add(particles);


    // MOUSE INTERACTION

    let mouseX = 0;
    let mouseY = 0;

    document.addEventListener("mousemove", (event) => {

        mouseX = (
            event.clientX / window.innerWidth - 0.5
        ) * 0.5;

        mouseY = (
            event.clientY / window.innerHeight - 0.5
        ) * 0.5;

    });


    // ANIMATION

    function animate() {

        requestAnimationFrame(animate);

        particles.rotation.y += 0.0008;
        particles.rotation.x += 0.0003;

        particles.rotation.y += mouseX * 0.001;
        particles.rotation.x += mouseY * 0.001;

        renderer.render(scene, camera);

    }

    animate();


    // RESPONSIVE

    window.addEventListener("resize", () => {

        camera.aspect =
            window.innerWidth / window.innerHeight;

        camera.updateProjectionMatrix();

        renderer.setSize(
            window.innerWidth,
            window.innerHeight
        );

        renderer.setPixelRatio(
            Math.min(window.devicePixelRatio, 2)
        );

    });

}